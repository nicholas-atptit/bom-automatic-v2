# Developer Guide: AIO Nexar Auto Pricer

Internal documentation for developers maintaining or extending the **AIO Nexar Auto Pricer**.

---

## 🏗 Architecture

```mermaid
graph TD
    Entry["main.py"] --> GUI["src/main_gui.py"]
    GUI --> Proc["src/processor.py"]
    GUI --> Config["src/config_loader.py"]
    Proc --> Config
    Proc --> API["src/nexar_client.py"]

    subgraph Presentation
    GUI
    end

    subgraph Business Logic
    Proc
    Config
    end

    subgraph API Layer
    API
    end
```

| Module | Role | Key Responsibility |
|---|---|---|
| `main.py` | Entry point | Launches `tkinter` root and `PriceApp` |
| `src/main_gui.py` | GUI | Tabs, file selection, key management, progress bar |
| `src/processor.py` | Core logic | Excel I/O, Nexar query orchestration, key rotation |
| `src/nexar_client.py` | API client | OAuth2 auth, JWT refresh, GraphQL execution |
| `src/config_loader.py` | Config | CRUD for `keys.json`, legacy `.inv` migration |

---

## 📁 Project Structure

```
bom-automatic-v2/
├── main.py                     ← Run this
├── AIO_Nexar.spec              ← PyInstaller config
├── keys.json                   ← Auto-generated at runtime
├── dist/AIO_Nexar.exe          ← Portable build
│
├── src/
│   ├── __init__.py
│   ├── main_gui.py             ← tkinter.ttk GUI with Notebook tabs
│   ├── processor.py            ← Excel processing + Nexar query loop
│   ├── nexar_client.py         ← HTTP session, token management
│   └── config_loader.py        ← keys.json read/write
│
└── docs/
    ├── USER_GUIDE.md
    └── DEVELOPER_GUIDE.md      ← You are here
```

---

## 🔑 Multi-Key Rotation Engine

The core innovation. Located in `src/processor.py`:

```python
nexar_clients: list[NexarClient] = []   # Pool of authenticated clients
current_key_idx: int = 0                 # Points to active client
```

### Flow:
1. On first call, `_get_active_client()` loads all credentials from `config_loader.load_credentials()` and creates `NexarClient` instances.
2. `get_min_price()` calls `client.get_query()` inside a `while True` loop.
3. If `NexarRateLimitError` is raised → `current_key_idx += 1` → loop retries with next client.
4. If all keys exhausted → `config_loader.prompt_new_credentials()` asks user for a new key via tkinter dialog.

### Exception hierarchy (defined in `src/nexar_client.py`):
| Exception | When raised | Processor behavior |
|---|---|---|
| `NexarRateLimitError` | GraphQL `errors` in response | Cycle to next key |
| `NexarAPIError` | Network error, bad JSON, auth failure | Abort current MPN, log error |
| `RuntimeError` | No credentials at all | Return empty result |

---

## 💱 Currency Conversion

Defined as a constant dict in `src/processor.py`:

```python
EXCHANGE_RATES = {
    "USD": 27000.0,
    "EUR": 30000.0,
    "VND": 1.0,
}
```

To update rates, edit this dictionary. Unknown currencies fall back to the USD rate with a console warning.

---

## 📝 Modifying the GraphQL Query

The query is the `GQL_QUERY` string constant in `src/processor.py`.

To add fields (e.g., stock availability):
1. Test your modified query in the [Nexar GraphQL Explorer](https://nexar.com/workspace/dashboard).
2. Update the `GQL_QUERY` string.
3. Update the parsing logic in `get_min_price()` to extract the new fields.

---

## 🧵 Threading Model

The GUI runs on the main thread. Excel processing runs in a daemon thread:

```
Main Thread (tkinter)          Worker Thread
─────────────────────          ─────────────
btn click → run_thread()
  ├─ disable buttons
  ├─ show progress bar
  └─ Thread(target=_run_process).start()
                               _run_process()
                                 ├─ process_file()
                                 │   ├─ get_min_price() × N rows
                                 │   └─ wb.save()
                                 └─ root.after(0, _process_done)
  _process_done()  ←──────────
  ├─ stop progress bar
  ├─ re-enable buttons
  └─ show result dialog
```

`root.after(0, callback)` is used to safely update tkinter widgets from the worker thread.

---

## 📦 Building the Executable

Prerequisites:
```bash
pip install pyinstaller openpyxl requests
```

Build:
```bash
pyinstaller AIO_Nexar.spec
```

The `.spec` file is configured with:
- **Entry point**: `main.py`
- **Hidden imports**: all `src.*` modules
- **`console=False`**: no command prompt window (pure GUI)
- **Single-file mode**: outputs one portable `.exe` to `dist/`

The `keys.json` file is created at runtime next to the `.exe`, not bundled inside it.

---

## 🔧 Common Maintenance Tasks

| Task | Where to look |
|---|---|
| Change exchange rates | `src/processor.py` → `EXCHANGE_RATES` |
| Modify Nexar query fields | `src/processor.py` → `GQL_QUERY` |
| Change Excel column detection | `src/processor.py` → `process_file()` header scan loop |
| Add new API key storage backend | `src/config_loader.py` |
| Adjust token refresh timing | `src/nexar_client.py` → `_refresh_if_expiring()` (currently 5 min) |
| Change GUI theme/style | `src/main_gui.py` → `__init__()` style configuration |
