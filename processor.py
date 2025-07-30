

from __future__ import annotations

import os
import time
import unicodedata
from datetime import datetime
from typing import Any, Tuple

from openpyxl import load_workbook
from openpyxl.styles import Font

from nexarClient import NexarClient
import config_loader


def normalize_str(s: Any) -> str:

    s = str(s or '').lower().strip()
    s = ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))
    s = s.replace(' ', '').replace('-', '')
    return s


def match_manufacturer(input_nsx: Any, api_manufacturer: Any) -> bool:
    """Check whether manufacturer names loosely match."""
    return normalize_str(input_nsx) in normalize_str(api_manufacturer) or normalize_str(api_manufacturer) in normalize_str(input_nsx)


# GraphQL query requesting sellers, price breaks and clickUrl for each offer.  The
# clickUrl field provides a direct link to the product page of the offer, while
# prices contains available quantity/price breaks with converted currency.
gqlQuery = '''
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
'''


# Internal singleton for the Nexar client.  It will be created on-demand
# using credentials loaded from config_loader.
nexar: NexarClient | None = None


def _ensure_client() -> NexarClient:
    """Return a valid NexarClient instance, prompting for credentials if necessary."""
    global nexar
    if nexar is not None:
        return nexar
    client_id, client_secret = config_loader.load_credentials()
    if not client_id or not client_secret:
        # Ask the user for new credentials via a dialog
        client_id, client_secret = config_loader.prompt_new_credentials()
        if not client_id or not client_secret:
            raise RuntimeError('No Nexar credentials provided')
    nexar = NexarClient(client_id, client_secret)
    return nexar


def get_min_price(mpn: str, quantity: int, nsx: str | None = None) -> Tuple[Any, Any, Any]:

    # Build variables for multi-match query
    queries = [{"start": 0, "limit": 10, "mpn": mpn}]
    variables = {"queries": queries}
    client = _ensure_client()
    try:
        results = client.get_query(gqlQuery, variables)
    except SystemExit:
        # Likely an error from the API (e.g. exceeding part limit).  Prompt for new key.
        new_id, new_secret = config_loader.prompt_new_credentials()
        if new_id and new_secret:
            global nexar
            nexar = NexarClient(new_id, new_secret)
            client = nexar
            results = client.get_query(gqlQuery, variables)
        else:
            # Cancelled by user
            return "", "", ""
    except Exception as exc:
        # Other unexpected exceptions
        print(f'Lỗi Nexar: {exc}')
        return "", "", ""

    sup = results.get('supMultiMatch', [])
    if not sup or not sup[0].get('parts'):
        print('Không tìm thấy part cho', mpn)
        return "", "", ""

    best_price: float | None = None
    best_distributor: str = ''
    best_url: str = ''

    for part in sup[0]['parts']:
        for seller in part.get('sellers', []):
            company = seller.get('company', {}) or {}
            distributor_name = company.get('name') or '(No Distributor)'
            for offer in seller.get('offers', []):
                offer_url = offer.get('clickUrl', '') or ''
                for price in offer.get('prices', []):
                    try:
                        offered_qty = int(price.get('quantity', 0))
                    except (ValueError, TypeError):
                        offered_qty = 0
                    if offered_qty <= quantity:
                        cur = price.get('convertedCurrency', 'USD')
                        try:
                            val = float(price.get('convertedPrice', 0))
                        except (ValueError, TypeError):
                            val = 0.0
                        price_vnd = val if cur == 'VND' else val * (27000 if cur == 'USD' else 30000)
                        if best_price is None or price_vnd < best_price:
                            best_price = price_vnd
                            best_distributor = distributor_name
                            best_url = offer_url or company.get('homepageUrl', '')

    if best_price is not None:
        return int(best_price), best_distributor, best_url
    print(f'Không có giá phù hợp qty hoặc NSX cho {mpn}')
    return "", "", ""


def process_file(input_path: str, output_path: str) -> Tuple[bool, str]:

    import shutil
    # Copy input to output before modifying
    try:
        shutil.copyfile(input_path, output_path)
    except Exception as exc:
        return False, f'Không thể sao chép file đầu vào: {exc}'

    wb = load_workbook(output_path)
    ws = wb.active

    # Tìm vị trí các cột 'NSX', 'Mã NSX' và 'Số lượng'
    nsx_col = mansx_col = qty_col = None
    nsx_row = mansx_row = qty_row = None
    # Duyệt tối đa 20 dòng đầu tìm header
    for i in range(1, 21):
        values = [str(cell.value).strip().lower() if cell.value else '' for cell in ws[i]]
        for idx, v in enumerate(values):
            if v == 'nsx' and nsx_col is None:
                nsx_col, nsx_row = idx + 1, i
            if v == 'mã nsx' and mansx_col is None:
                mansx_col, mansx_row = idx + 1, i
            if v == 'số lượng' and qty_col is None:
                qty_col, qty_row = idx + 1, i
        if nsx_col and mansx_col and qty_col:
            break
    if not (nsx_col and mansx_col and qty_col):
        return False, 'Không tìm thấy đủ 3 trường header!'

    header_row = max(nsx_row or 1, mansx_row or 1, qty_row or 1)
    data_start = header_row + 1

    # Thêm cột giá và distributor
    price_col = ws.max_column + 1
    distributor_col = price_col + 1
    ws.cell(row=header_row, column=price_col, value='Giá nhỏ nhất')
    ws.cell(row=header_row, column=distributor_col, value='Distributor')
    # Insert a date row above header_row to store run date
    ws.insert_rows(header_row)
    ws.cell(row=header_row, column=price_col, value=datetime.today().strftime('%d/%m/%Y'))
    ws.cell(row=header_row, column=price_col).font = Font(bold=True)

    # Ghi dữ liệu cho từng dòng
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
            dist_cell.value = distributor if distributor else '(Không có)'
            if url and isinstance(url, str) and url.startswith('http'):
                dist_cell.hyperlink = url
                dist_cell.style = 'Hyperlink'
            else:
                dist_cell.hyperlink = None
                dist_cell.style = 'Normal'
    wb.save(output_path)
    return True, f'Đã lưu file: {output_path}'