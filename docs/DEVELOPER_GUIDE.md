# Developer Guide — AIO Nexar Auto Pricer

Technical reference for maintaining and extending the application.

---

## Architecture

```mermaid
graph TD
    Entry["main.py"] --> GUI["src/main_gui.py"]
    GUI --> Proc["src/processor.py"]
    GUI --> Config["src/config_loader.py"]
    Proc --> Config
    Proc --> API["src/nexar_client.py"]
    Proc --> FX["src/currency.py"]

    subgraph Presentation
    GUI
    end

    subgraph Business Logic
    Proc
    Config
    FX
    end

    subgraph API Layer
    API
    end
```

## Module Reference

| Module | Lines | Role |
|---|---|---|
| `main.py` | ~15 | Entry point — creates `tk.Tk()` and launches `PriceApp` |
| `src/main_gui.py` | ~214 | GUI — 2-tab Notebook (processing + key management), threading |
| `src/processor.py` | ~250 | Core — Excel I/O, Nexar query loop, key rotation, price selection |
| `src/nexar_client.py` | ~114 | API — OAuth2 token fetch, JWT decode, GraphQL POST requests |
| `src/config_loader.py` | ~156 | Config — `keys.json` CRUD, legacy `.inv` migration, env var fallback |
| `src/currency.py` | ~108 | FX — Real-time exchange rates from free API, 1h cache, offline fallback |

---

## Key Design Patterns

### 1. Multi-Key Rotation (`src/processor.py`)

```python
nexar_clients: list[NexarClient] = []  # Pool of authenticated clients
current_key_idx: int = 0                # Active client pointer
```

**Flow:**
1. `_get_active_client()` lazily initializes clients from `config_loader.load_credentials()`.
2. `get_min_price()` wraps `client.get_query()` in a `while True` loop.
3. On `NexarRateLimitError` → increment `current_key_idx` → retry with next client.
4. All keys exhausted → `prompt_new_credentials()` (tkinter dialog).

### 2. Exception Hierarchy (`src/nexar_client.py`)

| Exception | Trigger | Processor Action |
|---|---|---|
| `NexarRateLimitError` | GraphQL `errors` field present | Cycle to next key |
| `NexarAPIError` | Network/auth/parse failure | Skip MPN, log error |
| `RuntimeError` | Zero valid credentials | Return empty result |

### 3. Real-Time Currency (`src/currency.py`)

**API:** [fawazahmed0/exchange-api](https://github.com/fawazahmed0/exchange-api) (free, no key, 150+ currencies)

**Strategy:**
1. Fetch all rates relative to VND → invert to get "VND per 1 unit of X".
2. Cache for 1 hour (`_CACHE_TTL_SECONDS = 3600`).
3. If primary CDN fails → fallback CDN → stale cache → hardcoded rates.

```python
# Fallback chain:
jsdelivr CDN → pages.dev CDN → stale cache → {usd: 27000, eur: 30000}
```

### 4. Threading Model (`src/main_gui.py`)

```
Main Thread (tkinter)           Worker Thread (daemon)
─────────────────────           ──────────────────────
btn click → run_thread()
  ├ disable UI
  ├ show progress bar
  └ Thread(target=_run_process)
                                _run_process()
                                  ├ process_file()
                                  │  ├ get_min_price() × N
                                  │  └ wb.save()
                                  └ root.after(0, _process_done)
  _process_done() ←────────────
  ├ stop progress
  ├ re-enable UI
  └ show result dialog
```

`root.after(0, cb)` marshals the callback back to the main thread safely.

---

## File System Layout

```
bom-automatic-v2/
├── main.py                      ← Entry point
├── AIO_Nexar.spec               ← PyInstaller config (console=False)
├── keys.json                    ← Runtime-generated API key store
├── dist/AIO_Nexar.exe           ← Portable build
│
├── src/
│   ├── __init__.py
│   ├── main_gui.py              ← PriceApp class (tkinter.ttk)
│   ├── processor.py             ← process_file(), get_min_price()
│   ├── nexar_client.py          ← NexarClient, get_token(), decode_jwt()
│   ├── config_loader.py         ← load/save/add/remove credentials
│   └── currency.py              ← convert_to_vnd(), get_exchange_rates()
│
└── docs/
    ├── USER_GUIDE.md
    └── DEVELOPER_GUIDE.md       ← You are here
```

---

## Configuration: `keys.json`

Auto-generated at runtime. Stored next to the executable.

```json
[
    {
        "client_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "client_secret": "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
    },
    {
        "client_id": "...",
        "client_secret": "..."
    }
]
```

**Credential resolution order:**
1. `keys.json` (primary)
2. Environment variables `NEXAR_CLIENT_ID` / `NEXAR_CLIENT_SECRET` (fallback)
3. Legacy `.inv` file (auto-migrated to `keys.json` on first load)

---

## Building the Executable

```bash
pip install pyinstaller openpyxl requests
pyinstaller AIO_Nexar.spec
```

**Spec highlights:**
- Entry: `main.py`
- Hidden imports: all `src.*` modules
- `console=False` → pure GUI, no cmd window
- Single-file output → `dist/AIO_Nexar.exe`

`keys.json` is **not** bundled — it's created at runtime next to the `.exe`.

---

## Quick Maintenance Reference

| Task | Location |
|---|---|
| Update offline fallback exchange rates | `src/currency.py` → `_FALLBACK_RATES` |
| Change rate cache duration | `src/currency.py` → `_CACHE_TTL_SECONDS` |
| Modify Nexar query fields | `src/processor.py` → `GQL_QUERY` |
| Change Excel column detection | `src/processor.py` → `process_file()` header scan |
| Adjust token refresh window | `src/nexar_client.py` → `_refresh_if_expiring()` |
| Change GUI theme or layout | `src/main_gui.py` → `__init__()` style config |
| Add new credential storage backend | `src/config_loader.py` |
| Change API request timeout | `src/nexar_client.py` → `get_query()` timeout param |

---

## Dependencies

| Package | Purpose | Required |
|---|---|---|
| `requests` | HTTP client (Nexar API + exchange rate API) | ✅ |
| `openpyxl` | Excel read/write | ✅ |
| `tkinter` | GUI (bundled with Python) | ✅ |
| `pyinstaller` | Build `.exe` | Build only |
