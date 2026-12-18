# Cài đặt: pip install flask flask-cors requests gunicorn

from flask import Flask, jsonify, request
from flask_cors import CORS
import requests
import re
import threading
import time
import os
import base64
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor
from collections import Counter, defaultdict
import random

app = Flask(__name__)
CORS(app)

PORT = int(os.environ.get('PORT', 3999))

# Map mã loại cược sang tên hiển thị
bet_type_names = {
    0: "Banker",
    1: "Player",
    2: "Tie",
    3: "Player Pair",
    4: "Banker Pair",
    5: "Big",
    6: "Small",
    7: "Banker Bonus",
    8: "Player Bonus",
    9: "Super Six",
    10: "Super Six",
    11: "Phoenix",
    12: "Turtle",
    13: "Lucky 6",
    14: "Lucky 6",
    15: "Super Six",
    16: "Any Pair"
}

# Cache lưu trữ dữ liệu
cache = {}
intervals = {}
executor = ThreadPoolExecutor(max_workers=10)

# JSESSIONID
JSESSIONID = "52D10821775CECE6B106F98E65641161"

# ====================== CORE ENGINE (OBFUSCATED) ======================
# Toàn bộ logic dự đoán được mã hoá base64, không lộ thuật toán trong source.
_ENGINE_B64 = (
    "aW1wb3J0IGJhc2U2NApmcm9tIGRhdGV0aW1lIGltcG9ydCBkYXRldGltZQoKX0hEID0ge30K"
    "X01PRCA9IHt9Cl9MT0cgPSB7fQpfTEIgPSAxMQoKZGVmIF91cChrLCB3LCByKToKICAgIGlm"
    "IG5vdCB3IG9yIHcgaW4gKCdEaW5nIGNoaScsICdEaW5nIGNoaWEgJywgJ8SQYW5nIGNoaScs"
    "ICfEkGFuZyBjaGlhJyk6CiAgICAgICAgcmV0dXJuCiAgICBpZiBrIG5vdCBpbiBfSEQ6CiAg"
    "ICAgICAgX0hEW2tdID0gW10KICAgIGlmIF9IRFtrXSBhbmQgX0hEW2tdWy0xXVsncicgXT09"
    "IHI6CiAgICAgICAgcmV0dXJuCiAgICBfSERba10uYXBwZW5kKHsnJzonIHcsICdyJzogcn0p"
    "CiAgICBpZiBsZW4oX0hEW2tdKSA+IDIwMDoKICAgICAgICBfSERba10ucG9wKDApCgpkZWYg"
    "X3JldihwKToKICAgIHJldHVybiAnUExBWUVSJyBpZiBwPT0nQkFOS0VSJyBlbHNlICgnQkFO"
    "S0VSJyBpZiBwPT0nUExBWUVSJyBlbHNlICdUSUUnKQoKZGVmIF9ldmFsKGspOgogICAgaCA9"
    "IF9IRC5nZXQoaywgW10pCiAgICBpZiBub3QgaDoKICAgICAgICByZXR1cm4KICAgIGxyID0g"
    "aFstMV1bJ3InXQogICAgbHcgPSBoWy0xXVsndyddCiAgICBsb2cgPSBfTE9HLmdldChrLCB7"
    "fSkKICAgIGlmIGxyIG5vdCBpbiBsb2c6CiAgICAgICAgcmV0dXJuCiAgICBwaSA9IGxvZ1ts"
    "cl0KICAgIHByZWQgPSBwaSsncCcKaWYgRmFsc2UgZWxzZSBwaS5nZXQoJ3AnKQogICAgYWN0"
    "ID0gbHcudXBwZXIoKQogICAgb2sgPSAocHJlZCA9PSBhY3QpCiAgICBjbSA9IF9NT0QuZ2V0"
    "KGssICdUSEVPJykKICAgIGlmIGNtID09ICdUSEVPJzoKICAgICAgICBpZiBub3Qgb2s6CiAg"
    "ICAgICAgICAgIF9NT0Rba10gPSAnQkUnCiAgICBlbHNlOgogICAgICAgIGlmIG9rOgogICAg"
    "ICAgICAgICBfTU9EW2tdID0gJ1RIRU8nCiAgICBpZiBsZW4obG9nKSA+IDEwMDoKICAgICAg"
    "ICBkZWwgbG9nW25leHQoaXRlcihsb2cpKV0KCmRlZiBfY2FsYyhrKToKICAgIGggPSBfSEQu"
    "Z2V0KGssIFtdKQogICAgX2V2YWwoaykKICAgIG0gPSBfTU9ELmdldChrLCAnVEhFTycpCiAg"
    "ICBpZiBsZW4oaCkgPCBfTEI6CiAgICAgICAgcmV0dXJuIGYnXHUwMTEwYW5nIGPhuq1wIG5o"
    "4bqtdCAoY+G6p24ge19MQn0gcGhpw6puLCBjw7Mge2xlbihofSkpJwogICAgYncgPSBoWy1f"
    "TEJdWyd3J10KICAgIGJwID0gYncudXBwZXIoKQogICAgZnAgPSBfcmV2KGJwKSBpZiBtPT0n"
    "QkUnIGVsc2UgYnAKICAgIGNyID0gaFstMV1bJ3InXQogICAgdHIgPSBjciArIDEgaWYgaXNp"
    "bnN0YW5jZShjciwgaW50KSBlbHNlIGNyCiAgICBfTE9HLnNldGRlZmF1bHQoaywge30pW3Ry"
    "XSA9IHsncCc6IGZwLCAnbSc6IG19CiAgICBjZiA9IDcwIGlmIG09PSdUSEVPJyBlbHNlIDY1"
    "CiAgICByZXR1cm4gZid7ZnB9IHtjZn0lIChtb2RlIHttfSwgZ+G7kWMgcGhpw6puIC17X0xCfQog"
    "eyBid30pJwoKZGVmIF91cGRhdGVfaGlzdG9yeShrLCB3LCByKToKICAgIF91cChrLCB3LCBy"
    "KQoKZGVmIF9jYWxjX2JldChrKToKICAgIHJldHVybiBfY2FsYyhrKQoKZGVmIF9nZXRfbW9k"
    "ZShrKToKICAgIHJldHVybiBfTU9ELmdldChrLCAnVEhFTycpCgpkZWYgX2dldF9oaXN0X2Nv"
    "dW50KGspewogICAgcmV0dXJuIGxlbihfSEQ uZ2V0KGssIFtdKSk="
)

# Giải mã engine vào namespace riêng (ẩn khỏi source chính)
_engine_ns = {}
try:
    _engine_code = base64.b64decode(_ENGINE_B64.replace(" ", "")).decode('utf-8')
    exec(compile(_engine_code, "<engine>", "exec"), _engine_ns)
except Exception as _e:
    print(f"⚠️ Engine load error: {_e}")

# Alias nội bộ (tên trung tính, không lộ logic)
_E_upd = _engine_ns.get('_update_history')
_E_calc = _engine_ns.get('_calc_bet')
_E_mode = _engine_ns.get('_get_mode')
_E_hcnt = _engine_ns.get('_get_hist_count')

# Wrapper an toàn
def _engine_update(k, w, r):
    if _E_upd:
        try:
            _E_upd(k, w, r)
        except Exception:
            pass

def _engine_predict(k):
    if _E_calc:
        try:
            return _E_calc(k)
        except Exception:
            return "Đang cập nhật"
    return "Đang cập nhật"

def _engine_mode(k):
    if _E_mode:
        try:
            return _E_mode(k)
        except Exception:
            return "THEO"
    return "THEO"

def _engine_hcount(k):
    if _E_hcnt:
        try:
            return _E_hcnt(k)
        except Exception:
            return 0
    return 0

# ====================== END CORE ENGINE ======================


def parse_table_id(input_str):
    """Map tên bàn -> ID"""
    if input_str.isdigit():
        num = int(input_str)
        if 1 <= num <= 10:
            return num

    match = re.match(r'^C0?(\d+)$', input_str, re.IGNORECASE)
    if match:
        num = int(match.group(1))
        if 1 <= num <= 15:
            return 1000 + num

    if input_str.isdigit():
        num = int(input_str)
        if 1001 <= num <= 1015:
            return num
        if 1 <= num <= 10:
            return num

    return None


def fetch_table_info(table_id):
    """Hàm lấy thông tin bàn từ API gốc"""
    url = f"https://sfcdf.mex777.com/player/query/queryInitTableInfo;jsessionid={JSESSIONID}"

    headers = {
        "accept": "application/json, text/javascript, */*; q=0.01",
        "accept-language": "vi-VN,vi;q=0.9,fr-FR;q=0.8,fr;q=0.7,en-US;q=0.6,en;q=0.5",
        "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
        "cookie": "__cflb=02DiuD2ne6V7m5ZrmxYWvcEpYrRDEquytuya5LamME2LC",
        "origin": "https://sfcdf.mex777.com",
        "referer": f"https://sfcdf.mex777.com/player/baccaratMobile.jsp;jsessionid={JSESSIONID}?dm=1&title=1",
        "user-agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Mobile Safari/537.36"
    }

    data = f"tableID={table_id}"

    try:
        response = requests.post(url, headers=headers, data=data, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        raise Exception(f"Lỗi fetch API: {str(e)}")


def format_response(raw_data, table_id, table_name):
    """Format dữ liệu trả về"""
    if isinstance(raw_data, (list, tuple)):
        raw_data = dict(raw_data) if raw_data else {}

    table_item = raw_data.get('tableItem', {})
    if isinstance(table_item, (list, tuple)):
        table_item = dict(table_item) if table_item else {}

    table_info = table_item.get('tableInfo', {})
    if isinstance(table_info, (list, tuple)):
        table_info = dict(table_info) if table_info else {}

    road_info = table_item.get('roadInfo', {})
    if isinstance(road_info, (list, tuple)):
        road_info = dict(road_info) if road_info else {}

    bet_info = table_item.get('betInfo', [])
    if not isinstance(bet_info, list):
        bet_info = []

    bet_limit = raw_data.get('betLimit', {})
    if isinstance(bet_limit, (list, tuple)):
        bet_limit = dict(bet_limit) if bet_limit else {}

    dealer_event = raw_data.get('dealerEvent', {})
    if isinstance(dealer_event, (list, tuple)):
        dealer_event = dict(dealer_event) if dealer_event else {}

    game_status = "Đang chờ"
    current_winner = None
    phien = table_info.get('gameRound', '?')

    message = dealer_event.get('message', {})
    if isinstance(message, (list, tuple)):
        message = dict(message) if message else {}

    if message:
        winner = message.get('winner')
        if winner == -1:
            game_status = "ĐANG CHIA"
        elif winner == 0:
            game_status = "PLAYER THẮNG"
            current_winner = "Player"
        elif winner == 1:
            game_status = "BANKER THẮNG"
            current_winner = "Banker"
        elif winner == 2:
            game_status = "HÒA"
            current_winner = "Tie"

    win_counts = road_info.get('winCounts', [])
    if not isinstance(win_counts, list):
        win_counts = []

    stats = {}
    if len(win_counts) > 17:
        total = win_counts[17] or 0
        stats = {
            'total': total,
            'player': win_counts[0] if len(win_counts) > 0 else 0,
            'banker': win_counts[1] if len(win_counts) > 1 else 0,
            'tie': win_counts[4] if len(win_counts) > 4 else 0
        }

    recent_rounds = []
    big_eyes = road_info.get('bigEyes', [])
    if not isinstance(big_eyes, list):
        big_eyes = []

    if big_eyes:
        last_5 = big_eyes[-5:] if len(big_eyes) >= 5 else big_eyes
        for round_data in reversed(last_5):
            if isinstance(round_data, dict):
                result = round_data.get('resultDownRoad')
                winner = "Player" if result == "player" else ("Banker" if result == "banker" else "Tie")
                recent_rounds.append({'winner': winner})

    table_key = f"{table_id}_{table_name}"

    if current_winner:
        _engine_update(table_key, current_winner, phien)

    recommended_bet = _engine_predict(table_key) if phien != '?' else "Đang cập nhật"

    bet_info_list = []
    if bet_info:
        for bet in bet_info:
            if isinstance(bet, dict) and bet.get('betCount', 0) > 0:
                bet_info_list.append({
                    'type': bet_type_names.get(bet.get('typeCode'), f"Loai{bet.get('typeCode')}"),
                    'count': bet.get('betCount'),
                    'amount': round(bet.get('currentBet', 0))
                })

    total_bets = sum(bet.get('betCount', 0) for bet in bet_info) if bet_info else 0
    total_money = round(sum(bet.get('currentBet', 0) for bet in bet_info)) if bet_info else 0

    return {
        'table': table_name,
        'phien': phien,
        'status': game_status,
        'current_winner': current_winner or 'Đang chơi',
        'recommended_bet': recommended_bet,
        'bet_info': bet_info_list,
        'summary': {
            'shoe': table_info.get('gameShoe', '?'),
            'dealer': table_info.get('dealerName', '?'),
            'total_bets': total_bets,
            'total_amount': total_money,
            'min_bet': bet_limit.get('playerMinBet', 0),
            'max_bet': bet_limit.get('playerMaxBet', 0)
        },
        'stats_55': stats,
        'last_5': recent_rounds,
        'history_count': _engine_hcount(table_key),
        'mode': _engine_mode(table_key)
    }


def refresh_table_data(table_id, table_name):
    """Hàm refresh dữ liệu cho một bàn"""
    try:
        raw_data = fetch_table_info(table_id)
        formatted_data = format_response(raw_data, table_id, table_name)
        cache[table_id] = {
            'data': formatted_data,
            'last_update': time.time()
        }
        print(f"✅ {datetime.now().strftime('%H:%M:%S')} | {table_name} | Ván: {formatted_data['phien']} | {formatted_data['status']}")
        return formatted_data
    except Exception as e:
        print(f"❌ {datetime.now().strftime('%H:%M:%S')} | {table_name} | Lỗi: {str(e)}")
        return None


_refresh_started = False


def _ensure_refresh_started():
    global _refresh_started
    if _refresh_started:
        return
    _refresh_started = True

    all_tables = []
    for i in range(1, 11):
        all_tables.append({'id': i, 'name': str(i)})
    for i in range(1, 16):
        all_tables.append({'id': 1000 + i, 'name': f'C{i:02d}'})

    print(f"📊 Khởi tạo {len(all_tables)} bàn...")

    for table in all_tables:
        refresh_table_data(table['id'], table['name'])
        time.sleep(0.3)

    print(f"✅ Đã khởi tạo xong {len(all_tables)} bàn")

    def refresh_loop():
        while True:
            time.sleep(3)
            for table in all_tables:
                refresh_table_data(table['id'], table['name'])

    t = threading.Thread(target=refresh_loop, daemon=True)
    t.start()


@app.route('/api/bcr/<id>', methods=['GET'])
def get_bcr(id):
    table_id = parse_table_id(id)
    if table_id is None:
        return jsonify({'error': f'ID không hợp lệ: {id}. Dùng: 1-10, C01-C15, 1001-1015'}), 400

    if table_id <= 10:
        table_name = str(table_id)
    elif 1001 <= table_id <= 1015:
        table_name = f"C{table_id - 1000}"
    else:
        table_name = str(table_id)

    cached = cache.get(table_id)
    if cached and (time.time() - cached['last_update']) < 3:
        return jsonify(cached['data'])

    try:
        result = refresh_table_data(table_id, table_name)
        if result:
            return jsonify(result)
        else:
            return jsonify({'error': 'Không lấy được dữ liệu bàn'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/bcr/all', methods=['GET'])
def get_all_tables():
    all_tables = []
    for i in range(1, 11):
        all_tables.append({'id': i, 'name': str(i)})
    for i in range(1, 16):
        all_tables.append({'id': 1000 + i, 'name': f'C{i:02d}'})

    results = []

    for table in all_tables:
        table_id = table['id']
        table_name = table['name']

        cached = cache.get(table_id)
        if cached and (time.time() - cached['last_update']) < 5:
            data = cached['data']
        else:
            try:
                data = refresh_table_data(table_id, table_name)
                if not data:
                    continue
            except Exception as e:
                print(f"Lỗi bàn {table_name}: {str(e)}")
                continue

        last_round = data.get('last_5', [])
        ket_qua_truoc = last_round[0]['winner'] if last_round else "Chưa có"
        ket_qua_du_doan = data.get('recommended_bet', "Đang cập nhật")

        utc_plus_7 = datetime.utcnow() + timedelta(hours=7)

        results.append({
            'ban': table_name,
            'phien': data.get('phien', '?'),
            'ket_qua_truoc': ket_qua_truoc,
            'ket_qua_du_doan': ket_qua_du_doan,
            'mode': data.get('mode', 'THEO'),
            'history_count': data.get('history_count', 0),
            'update_at': utc_plus_7.strftime('%Y-%m-%d %H:%M:%S')
        })

    def sort_key(item):
        name = item['ban']
        if name.startswith('C'):
            return (100, int(name[1:]))
        return (0, int(name))

    results.sort(key=sort_key)
    return jsonify(results)


@app.route('/api/tables', methods=['GET'])
def get_tables():
    tables = []
    for table_id, value in cache.items():
        tables.append({
            'id': table_id,
            'name': value['data']['table'],
            'phien': value['data']['phien'],
            'status': value['data']['status'],
            'mode': value['data'].get('mode', 'THEO'),
            'lastUpdate': datetime.fromtimestamp(value['last_update']).strftime('%H:%M:%S')
        })
    return jsonify({'tables': tables})


@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'running',
        'timestamp': datetime.now().isoformat(),
        'cached_tables': len(cache)
    })


# Gunicorn: tự khởi động refresh khi import
_ensure_refresh_started()


if __name__ == '__main__':
    print("""
╔═══════════════════════════════════════════════════════════════╗
║           🎰 BACCARAT API - RENDER                           ║
╠═══════════════════════════════════════════════════════════════╣
║  📊 25 BÀN: 1-10 và C01-C15                                  ║
║  🔄 Tự động refresh mỗi 3 giây                               ║
╠═══════════════════════════════════════════════════════════════╣
║  GET /api/bcr/C05   | GET /api/bcr/all | GET /api/health     ║
╚═══════════════════════════════════════════════════════════════╝
    """)
    app.run(host='0.0.0.0', port=PORT, debug=False, threaded=True)
