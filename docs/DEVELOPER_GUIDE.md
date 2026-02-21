# Developer Guide: AIO Nexar Auto Pricer

Welcome to the internal documentation for the **AIO Nexar Auto Pricer** desktop application. This tool automates filling out Excel spreadsheets with minimum part prices utilizing the [Nexar API](https://nexar.com/).

## 🏗 Architecture Overview

The application is structured into four main isolated Python modules to separate UI from business logic and API communication.

```mermaid
graph TD;
    GUI[main_gui.py] --> Config[config_loader.py]
    GUI --> Proc[processor.py]
    Proc --> Config
    Proc --> API[nexarClient.py]
    
    subgraph Core Logic
    Proc
    Config
    end
    
    subgraph Data Layer
    API
    end
```

### 1. `main_gui.py` (Presentation Layer)
- Built using Python's built-in `tkinter` and `tkinter.ttk` themed widgets.
- Uses a `Notebook` (Tabs) to split the view between "Processing" and "Settings / API Keys".
- Leverages `threading.Thread` to prevent the UI from freezing when processing large Excel files synchronously via `processor.py`.

### 2. `processor.py` (Business Logic Layer)
- Extracts manufacturer part numbers (MPNs), quantities, and manufacturers from Excel (`openpyxl`).
- Coordinates the execution of `GQL_QUERY` through the API layer.
- Parses the complex JSON graph payload from Nexar.
- Contains the `EXCHANGE_RATES` dictionary to convert international currencies (e.g., USD, EUR) to VND. Configure this dictionary if currency exchange rates shift.

### 3. `nexarClient.py` (API / Data Layer)
- Handles OAuth2 connection against `identity.nexar.com` to fetch expiring JSON Web Tokens (JWT).
- Securely pads and decodes the JWT to check `exp` times—automatically refreshing the token 5 minutes before expiry.
- Manages HTTP Sessions to minimize TCP handshake overhead.
- Raises explicit custom exceptions (`NexarRateLimitError`, `NexarAPIError`) instead of returning generic errors.

### 4. `config_loader.py` (Configuration Layer)
- Parses the `keys.json` file on disk.
- Exposes CRUD (Create, Read, Update, Delete) methods strictly for `main_gui.py` to allow users to add/remove multiple API keys dynamically.
- Has legacy code `_migrate_inv_to_json()` ensuring older versions using `.inv` migrate transparently to `keys.json`.

---

## 🔑 Background: Multi-Key Rotation Engine

Nexar API heavily limits parts queries on free or base tier accounts. To combat failing processes midway through a 5,000-row spreadsheet, `processor.py` implements a fallback loop mapping over credential instances loaded from `config_loader.py`.

### How it works:
1. `nexar_clients: list[NexarClient]` stores valid client connections.
2. An integer acts as a pointer: `current_key_idx`.
3. If `client.get_query()` raises a `NexarRateLimitError`, the `processor` catches it explicitly.
4. It increments `current_key_idx += 1` to switch clients smoothly and restarts the `while` loop block without abandoning the row or crashing.

---

## 🛠 Modifying the GraphQL Request
If you need to tweak the data received (e.g., grabbing stock availability alongside price), simply modify the `GQL_QUERY` constant located at the top of `processor.py`.

Make sure you refer to the [Nexar GraphQL Explorer](https://nexar.com/workspace/dashboard) to test your queries before hardcoding them!

---

## 📦 Building the Executable

The repo provides a pre-configured PyInstaller `.spec` file (`AIO_Nexar.spec`). 
To package the app into a standalone `.exe` so that standard users do not need to install Python runtime dependencies:

```bash
# Provide it via PyInstaller
python -m PyInstaller AIO_Nexar.spec
```
The resulting uncompressed executable application will output into the `/dist/` folder.
