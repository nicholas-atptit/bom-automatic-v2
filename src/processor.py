"""Excel processing module.

Reads BOM Excel files, queries Nexar for component pricing,
and writes minimum prices back to a new Excel file.
Supports automatic API key rotation on rate limit errors.
"""

from __future__ import annotations

import shutil
import unicodedata
from datetime import datetime
from typing import Any, Tuple

from openpyxl import load_workbook  # type: ignore
from openpyxl.styles import Font    # type: ignore

from src.nexar_client import NexarClient, NexarRateLimitError, NexarAPIError
from src import config_loader


# ==============================================================================
# Business Constants
# ==============================================================================
EXCHANGE_RATES = {
    "USD": 27000.0,
    "EUR": 30000.0,
    "VND": 1.0,
}

GQL_QUERY = """
query csvDemo($queries: [SupPartMatchQuery!]!) {
  supMultiMatch(currency: "VND", queries: $queries) {
    parts {
      mpn
      name
      sellers {
        company {
          id
          name
          homepageUrl
          slug
        }
        offers {
          clickUrl
          prices {
            quantity
            convertedPrice
            convertedCurrency
          }
        }
      }
    }
  }
}
"""


# ==============================================================================
# Client Pool (Multi-Key Rotation)
# ==============================================================================
nexar_clients: list[NexarClient] = []
current_key_idx: int = 0


def _get_active_client() -> NexarClient:
    """Return the active NexarClient, initializing or cycling as needed."""
    global nexar_clients, current_key_idx

    if not nexar_clients:
        creds = config_loader.load_credentials()
        for cid, csec in creds:
            try:
                nexar_clients.append(NexarClient(cid, csec))
            except Exception as e:
                print(f"Skipping invalid credential: {e}")

    while True:
        if not nexar_clients or current_key_idx >= len(nexar_clients):
            cid, csec = config_loader.prompt_new_credentials()
            if not cid or not csec:
                raise RuntimeError("No valid Nexar credentials available.")
            try:
                nexar_clients.append(NexarClient(cid, csec))
            except Exception as e:
                print(f"New credential failed: {e}")
                continue
            current_key_idx = len(nexar_clients) - 1

        return nexar_clients[current_key_idx]


# ==============================================================================
# Helper Functions
# ==============================================================================
def normalize_str(s: Any) -> str:
    """Normalize strings for loose matching (strip accents, spaces, hyphens)."""
    s = str(s or "").lower().strip()
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))
    return s.replace(" ", "").replace("-", "")


def match_manufacturer(input_nsx: Any, api_manufacturer: Any) -> bool:
    """Check whether manufacturer names loosely match."""
    a, b = normalize_str(input_nsx), normalize_str(api_manufacturer)
    return a in b or b in a


def _convert_currency(price: float, currency: str) -> float:
    """Convert a price to VND using the EXCHANGE_RATES lookup."""
    rate = EXCHANGE_RATES.get(currency.upper())
    if rate is None:
        print(f"WARNING: Unknown currency '{currency}'. Defaulting to USD rate.")
        rate = EXCHANGE_RATES["USD"]
    return price * rate


# ==============================================================================
# Core Logic
# ==============================================================================
def get_min_price(mpn: str, quantity: int, nsx: str | None = None) -> Tuple[str | int, str, str]:
    """Query Nexar for MPN pricing. Auto-cycles API keys on rate limit errors."""
    global current_key_idx
    variables = {"queries": [{"start": 0, "limit": 10, "mpn": mpn}]}

    results: dict = {}
    while True:
        try:
            client = _get_active_client()
        except RuntimeError:
            return "", "", ""

        try:
            results = client.get_query(GQL_QUERY, variables)
            break
        except NexarRateLimitError:
            print("Rate limit reached. Cycling to next API key...")
            current_key_idx += 1
        except NexarAPIError as e:
            print(f"Nexar API Error: {e}")
            return "", "", ""
        except Exception as e:
            print(f"Unknown error: {e}")
            return "", "", ""

    sup = results.get("supMultiMatch", [])
    if not sup or not sup[0].get("parts"):
        print(f"Not found: {mpn}")
        return "", "", ""

    best_price: float | None = None
    best_distributor: str = ""
    best_url: str = ""

    for part in sup[0].get("parts", []):
        for seller in part.get("sellers", []):
            company = seller.get("company", {}) or {}
            distributor_name = company.get("name") or "(No Distributor)"

            for offer in seller.get("offers", []):
                offer_url = offer.get("clickUrl", "") or ""

                for price_node in offer.get("prices", []):
                    try:
                        offered_qty = int(price_node.get("quantity", 0))
                    except (ValueError, TypeError):
                        offered_qty = 0

                    if offered_qty <= quantity:
                        cur = price_node.get("convertedCurrency", "USD")
                        try:
                            val = float(price_node.get("convertedPrice", 0))
                        except (ValueError, TypeError):
                            val = 0.0

                        price_vnd = _convert_currency(val, cur)

                        if best_price is None or price_vnd < best_price:
                            best_price = price_vnd
                            best_distributor = distributor_name
                            best_url = offer_url or company.get("homepageUrl", "")

    if best_price is not None:
        return int(best_price), best_distributor, best_url

    print(f"No matching price/qty for {mpn}")
    return "", "", ""


def process_file(input_path: str, output_path: str) -> Tuple[bool, str]:
    """Main processing pipeline: read Excel → query Nexar → write results."""
    try:
        shutil.copyfile(input_path, output_path)
    except Exception as exc:
        return False, f"Không thể sao chép file đầu vào: {exc}"

    try:
        wb = load_workbook(output_path)
        ws = wb.active
    except Exception as exc:
        return False, f"Lỗi mở file: {exc}"

    # Detect header columns dynamically
    nsx_col = mansx_col = qty_col = None
    nsx_row = mansx_row = qty_row = None

    for i in range(1, 21):
        values = [str(cell.value).strip().lower() if cell.value else "" for cell in ws[i]]
        for idx, v in enumerate(values):
            if v == "nsx" and nsx_col is None:
                nsx_col, nsx_row = idx + 1, i
            if v == "mã nsx" and mansx_col is None:
                mansx_col, mansx_row = idx + 1, i
            if v == "số lượng" and qty_col is None:
                qty_col, qty_row = idx + 1, i
        if nsx_col and mansx_col and qty_col:
            break

    if not (nsx_col and mansx_col and qty_col):
        return False, "Không tìm thấy đủ 3 cột header (NSX, Mã NSX, Số lượng)!"

    header_row = max(nsx_row or 1, mansx_row or 1, qty_row or 1)
    data_start = header_row + 1

    price_col = ws.max_column + 1
    distributor_col = price_col + 1

    ws.cell(row=header_row, column=price_col, value="Giá nhỏ nhất")
    ws.cell(row=header_row, column=distributor_col, value="Distributor")
    ws.insert_rows(header_row)
    ws.cell(row=header_row, column=price_col, value=datetime.today().strftime("%d/%m/%Y"))
    ws.cell(row=header_row, column=price_col).font = Font(bold=True)

    for row in range(data_start + 1, ws.max_row + 1):
        nsx_val = ws.cell(row=row, column=nsx_col).value
        mansx_val = ws.cell(row=row, column=mansx_col).value
        qty_val = ws.cell(row=row, column=qty_col).value

        if nsx_val and mansx_val and qty_val:
            try:
                qty_int = int(qty_val)
            except (ValueError, TypeError):
                qty_int = 0

            price, distributor, url = get_min_price(str(mansx_val), qty_int, str(nsx_val))

            price_cell = ws.cell(row=row, column=price_col)
            price_cell.value = price
            price_cell.font = Font(bold=True)

            dist_cell = ws.cell(row=row, column=distributor_col)
            dist_cell.value = distributor if distributor else "(Không có)"

            if url and isinstance(url, str) and url.startswith("http"):
                dist_cell.hyperlink = url
                dist_cell.style = "Hyperlink"
            else:
                dist_cell.hyperlink = None
                dist_cell.style = "Normal"

    wb.save(output_path)
    return True, f"Hoàn thành xuất báo giá: {output_path}"
