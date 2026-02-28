from flask import Flask, render_template, jsonify, request
import os
import random
import time
import requests
import json
from dotenv import load_dotenv

# Load .env file from one directory up (project root)
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env'))

app = Flask(__name__)

# Generate 200 Mock Companies for Scoreboard
def generate_mock_companies():
    base_names = [
        "Google", "Naver", "Kakao", "Line", "Facebook", "Instagram", "Twitter (X)", "TikTok", "YouTube", "Netflix",
        "Coupang", "Baemin", "Toss", "Carrot Market", "11st", "Gmarket", "Auction", "Interpark", "Yes24", "Kyobo",
        "Samsung Electronics", "LG Electronics", "SK Telecom", "KT", "LG U+", "CJ ONE", "Lotte Members", "Shinsegae", "Hyundai Card",
        "KB Star Banking", "Shinhan Sol", "Woori Won", "Hana 1Q", "NH Bank", "Kakao Bank", "K-Bank", "Toss Bank",
        "Upbit", "Bithumb", "Coinone", "Korbit", "Gopax", "Binance", "Coinbase",
        "Nexon", "NCSoft", "Netmarble", "Krafton", "Pearl Abyss", "Smilegate", "Com2uS", "Kakao Games",
        "Wavve", "Tving", "Watcha", "Disney+", "Apple TV", "Amazon Prime Video",
        "Musinsa", "Zigzag", "Ably", "Brandi", "Market Kurly", "Oasis Market", "SSG.COM",
        "Yanolja", "YeogiEottae", "Airbnb", "Agoda", "Hotels.com", "Expedia", "Skyscanner",
        "Uber", "Grab", "Socar", "Green Car", "Kakao T", "T Map", "Naver Map",
        "Zoom", "Slack", "Microsoft Teams", "Discord", "Notion", "Figma", "Canva", "Trello", "Asana",
        "Adobe Creative Cloud", "Microsoft 365", "Apple ID", "Steam", "Epic Games", "PlayStation Network", "Xbox Live",
        "Twitch", "afreecaTV", "Chzzk", "Riot Games", "Blizzard Battle.net", "Ubisoft Connect", "EA App",
        "ChatGPT", "Claude", "Gemini", "Perplexity", "Midjourney", "DeepL",
        "Wanted", "LinkedIn", "Blind", "Remember", "JobKorea", "Saramin"
    ]
    
    prefixes = ["Alpha", "Beta", "Mega", "Hyper", "Cyber", "Global", "Next", "Smart", "Future", "Ace", "Best", "Top", "Ultra", "Prime", "Rapid", "Blue", "Red", "Green", "One", "Star"]
    suffixes = ["Tech", "Systems", "Solutions", "Soft", "Data", "Cloud", "Pay", "Bank", "Corp", "Inc", "Labs", "Network", "Media", "Games", "Store", "Shop", "Mall", "Link", "Connect", "Hub"]
    
    # Procedurally generate names until we have 200
    while len(base_names) < 200:
        p = random.choice(prefixes)
        s = random.choice(suffixes)
        num = random.randint(1, 100)
        new_name = f"{p}{s}"
        if random.random() > 0.5: new_name += f" {num}"
        if new_name not in base_names:
            base_names.append(new_name)
        
    scores_list = []
    
    for name in base_names[:200]:
        base_score = random.randint(50, 99)
        
        # Adjust score based on 'reputation' simulation (purely mock)
        if name in ["Google", "Naver", "Apple ID", "Microsoft 365"]:
            base_score = random.randint(90, 100)
            
        status = "safe"
        leaks = []
        encryption = True
        two_factor = True
        
        if base_score < 70:
            status = "danger"
            encryption = random.choice([True, False])
            leaks = [{"date": "2024-12", "desc": "Critial Database Leak"}]
        elif base_score < 85:
            status = "warning"
            leaks = [{"date": "2023-Late", "desc": "Potential API Exposure"}] if random.random() > 0.7 else []
            
        scores_list.append({
            "name": name,
            "score": base_score,
            "status": status,
            "leaks": leaks,
            "encryption": encryption,
            "two_factor": two_factor if base_score > 60 else False,
            "response_speed": "Fast (24h)" if base_score > 80 else "Slow (>3 days)"
        })
        
    # Sort by score for leaderboard effect
    return sorted(scores_list, key=lambda x: x['score'], reverse=True)

COMPANY_SCORES = generate_mock_companies()

# Ensure mock risk files exist for demonstration
RISK_DIR = os.path.join(os.path.dirname(__file__), 'mock_risk_files')
if not os.path.exists(RISK_DIR):
    os.makedirs(RISK_DIR)

def create_dummy_files():
    dummies = ["personal_info.txt", "passwords.txt", "card_details.json"]
    for d in dummies:
        path = os.path.join(RISK_DIR, d)
        if not os.path.exists(path):
            with open(path, 'w', encoding='utf-8') as f:
                f.write("This is a dummy file simulating sensitive data leak.")

create_dummy_files()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/url-scanner')
def url_scanner():
    return render_template('url_scanner.html')

@app.route('/leak-status')
def leak_status():
    return render_template('leak_status.html')

@app.route('/file-scanner')
def file_scanner():
    return render_template('file_scanner.html')

import google.generativeai as genai
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# AI Length Mapping for consistent output sizes
AI_LENGTH_MAP = {
    'short': '최대한 간결하게, 약 200자 내외의 분석 내용을 제공하십시오.',
    'medium': '중간 정도의 분량으로, 약 400자 내외로 상세 분석 내용을 설명하십시오.',
    'long': '상세한 리포트 형식으로, 약 600자 이상의 깊이 있는 분석 내용을 제공하십시오.'
}

# Naver API Credentials
NAVER_CLIENT_ID = os.getenv("NAVER_CLIENT_ID")
NAVER_CLIENT_SECRET = os.getenv("NAVER_CLIENT_SECRET")

def search_naver(query):
    if not query: return ""
    try:
        url = "https://openapi.naver.com/v1/search/webkr.json"
        headers = {
            "X-Naver-Client-Id": NAVER_CLIENT_ID,
            "X-Naver-Client-Secret": NAVER_CLIENT_SECRET
        }
        params = {"query": query, "display": 3}
        resp = requests.get(url, headers=headers, params=params)
        if resp.status_code == 200:
            data = resp.json()
            items = data.get('items', [])
            if not items: return "No modification."
            
            result_str = "[Naver Search Results]\n"
            for item in items:
                title = item['title'].replace('<b>', '').replace('</b>', '')
                desc = item['description'].replace('<b>', '').replace('</b>', '')
                result_str += f"- {title}: {desc}\n"
            return result_str
        return "Search failed."
    except Exception as e:
        return f"Search error: {e}"



# list of common url shorteners
SHORTENERS = ["bit.ly", "goo.gl", "tinyurl.com", "ow.ly", "t.co", "is.gd", "buff.ly", "cutt.ly", "me2.do"]
SUSPICIOUS_TLDS = [".xyz", ".top", ".club", ".info", ".cn", ".ru", ".cc"]

def analyze_url_safety(target):
    """
    Performs deep inspection of a URL for security risks based on 5 core criteria.
    """
    import re
    from urllib.parse import urlparse, parse_qs

    report = {
        "is_url": False,
        "ssl_valid": False,
        "redirect_chain": [],
        "final_url": target,
        "shortener_detected": False,
        "suspicious_patterns": [],
        "server_info": "Unknown",
        "msg": "",
        "checklist": {
            "https_enforced": False,
            "no_sensitive_info": True,
            "input_sanitized": True,
            "no_open_redirect": True,
            "hsts_enabled": False
        }
    }
    
    # 1. Basic URL Detection
    if not (target.startswith('http://') or target.startswith('https://')):
        # Try to prepend https if it looks like a domain
        if '.' in target and '@' not in target:
            target = "https://" + target
        else:
            report["msg"] = "Not a valid URL structure"
            return report

    report["is_url"] = True
    
    # Parse URL
    parsed = urlparse(target)
    query = parsed.query
    
    # Criterion 1: HTTPS (SSL/TLS) Encryption
    if target.startswith('https://'):
        report["checklist"]["https_enforced"] = True
    else:
        report["suspicious_patterns"].append("Not using HTTPS (Plain HTTP)")

    # Criterion 2: No Sensitive Info in URL
    # Check query parameters for keywords
    sensitive_keys = ['password', 'passwd', 'pwd', 'secret', 'token', 'apikey', 'key', 'session', 'sid', 'ssn', 'card']
    if any(key in query.lower() for key in sensitive_keys):
        report["checklist"]["no_sensitive_info"] = False
        report["suspicious_patterns"].append("Sensitive Info (Password/Key) exposed in URL")

    # Criterion 3: Input Verification (Sanitization)
    # Check for obvious XSS or SQLi patterns in the URL itself
    risky_chars = ['<script', '%3Cscript', 'javascript:', 'alert(', 'union select', "' or '1'='1"]
    if any(pattern in target.lower() for pattern in risky_chars):
        report["checklist"]["input_sanitized"] = False
        report["suspicious_patterns"].append("Potential malicious payload (XSS/SQLi) detected")

    # Criterion 4: Open Redirect Prevention
    # Check if a parameter looks like another URL
    redirect_keys = ['redirect', 'url', 'goto', 'next', 'dest', 'target']
    qs = parse_qs(query)
    for k, v in qs.items():
        if any(rk in k.lower() for rk in redirect_keys):
            # Check if value is a URL (http/https)
            if any(val.lower().startswith('http') for val in v):
                report["checklist"]["no_open_redirect"] = False
                report["suspicious_patterns"].append("Potential Open Redirect Vulnerability")
                break
    
    # Pattern Analysis (Shorteners, TLDs, IPs)
    if re.search(r'https?://\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', target):
        report["suspicious_patterns"].append("Direct IP Address Usage")
        
    for s in SHORTENERS:
        if s in target:
            report["shortener_detected"] = True
            report["suspicious_patterns"].append(f"URL Shortener Detected ({s})")
            break
            
    for tld in SUSPICIOUS_TLDS:
        if target.endswith(tld) or f"{tld}/" in target:
             report["suspicious_patterns"].append(f"Suspicious TLD ({tld})")
    
    # Execute Request for Check 5 & Verification
    try:
        resp = requests.get(target, timeout=5, verify=True, allow_redirects=True)
        
        if resp.url.startswith('https://'):
            report["ssl_valid"] = True
        
        # Track Redirects
        if len(resp.history) > 0:
            chain = [r.url for r in resp.history]
            report["redirect_chain"] = chain
            report["final_url"] = resp.url
            if len(chain) > 2:
                report["suspicious_patterns"].append("Excessive Redirects")
            if report["shortener_detected"]:
                 report["msg"] += f"Shortener resolved to: {resp.url}. "

        report["server_info"] = resp.headers.get('Server', 'Hidden')
        
        # Criterion 5: HSTS Configuration
        hsts = resp.headers.get('Strict-Transport-Security')
        if hsts:
            report["checklist"]["hsts_enabled"] = True
        else:
            # Not strictly scanning 'suspicious', but noting it for the report
            pass 
            
    except requests.exceptions.SSLError:
        report["suspicious_patterns"].append("Invalid/Expired SSL Certificate")
        report["checklist"]["https_enforced"] = False # Failed validation
    except requests.exceptions.ConnectionError:
        report["msg"] += "Server Unreachable. "
    except Exception as e:
        report["msg"] += f"Scan Error: {str(e)} "
        
    return report

def calculate_fixed_score(tech_report, naver_info):
    """
    Calculates a deterministic security score (0-100) based on technical analysis
    and external intelligence, ensuring consistency.
    """
    score = 100
    
    # Technical Penalties
    if not tech_report.get('checklist', {}).get('https_enforced'):
        score -= 20
    if not tech_report.get('ssl_valid'):
        score -= 10
    if not tech_report.get('checklist', {}).get('no_sensitive_info'):
        score -= 30
    if not tech_report.get('checklist', {}).get('input_sanitized'):
        score -= 40
    if not tech_report.get('checklist', {}).get('no_open_redirect'):
        score -= 15
    
    if "Suspicious TLD" in str(tech_report.get('suspicious_patterns')):
        score -= 10
    if "Direct IP Address Usage" in str(tech_report.get('suspicious_patterns')):
        score -= 15
    if tech_report.get('shortener_detected'):
        score -= 5
    if len(tech_report.get('redirect_chain', [])) > 2:
        score -= 5

    # Naver Intelligence Penalties (Scam reports)
    if "Scam" in naver_info or "피싱" in naver_info or "사기" in naver_info:
        score -= 30
        
    return max(0, min(100, score))

@app.route('/api/scan', methods=['POST'])
def scan_leak():
    data = request.json
    target = data.get('target', '')
    source = data.get('source', 'unknown')
    sender = data.get('sender', 'unknown')
    context = data.get('context', '')
    
    if not target:
        return jsonify({"error": "Target (Email or URL) is required"}), 400

    # User Settings
    settings = data.get('settings', {})
    ai_length_setting = settings.get('ai_length', 'medium')
    ai_style = settings.get('ai_style', 'professional')
    sim_24h = settings.get('sim_24h', False)

    # Stricter mapping for AI length control
    ai_length_instruction = AI_LENGTH_MAP.get(ai_length_setting, AI_LENGTH_MAP['medium'])

    # 1. Search Naver for reputation/scam reports
    naver_info = search_naver(target)
    
    # 2. Deep URL Security Analysis
    tech_report = analyze_url_safety(target)
    
    tech_summary = f"""
    [Technical Security Analysis]
    - URL Structure: {'Valid' if tech_report['is_url'] else 'Invalid'}
    - Final Destination: {tech_report['final_url']}
    - Shortener Detected: {tech_report['shortener_detected']}
    - Suspicious Patterns: {', '.join(tech_report['suspicious_patterns']) if tech_report['suspicious_patterns'] else 'None'}
    
    [5-Point Security Checklist]
    1. HTTPS Enforced: {'✅ Pass' if tech_report['checklist']['https_enforced'] else '❌ Fail'}
    2. No Sensitive Info in URL: {'✅ Pass' if tech_report['checklist']['no_sensitive_info'] else '❌ Fail (Sensitive data visible in URL)'}
    3. Input Sanitization (XSS/SQLi): {'✅ Pass' if tech_report['checklist']['input_sanitized'] else '❌ Fail (Potential payload detected)'}
    4. Open Redirect Prevention: {'✅ Pass' if tech_report['checklist']['no_open_redirect'] else '❌ Fail (Open redirect parameter detected)'}
    5. HSTS Enabled: {'✅ Pass' if tech_report['checklist']['hsts_enabled'] else '⚠️ Warning (Header missing)'}
    """
    
    # Calculate Deterministic Score
    fixed_score = calculate_fixed_score(tech_report, naver_info)

    # Use Gemini to simulate/analyze the risk with full context
    try:
        
        prompt = f"""
        당신은 세계 최고의 사이버 보안 조사관입니다. 수신된 의심스러운 항목에 대해 정밀 조사를 수행하십시오.
        조사 시 다음의 '개인정보 보호 10대 핵심 기준'을 반드시 참고하여 분석하십시오:
        
        [보안 평가 10대 기준]
        1. 민감 정보 포함 여부 (주민번호/계좌번호 등 노출)
        2. 비밀번호 암호화 여부 (평문 저장 여부)
        3. 접근 권한 관리 수준
        4. 외부 해킹 보안 수준 (방화벽/패치)
        5. 수집 범위 적절성 (과도한 수집 여부)
        6. 보관 기간 준수 여부
        7. 제3자 제공/공유 여부
        8. 내부자 보안 교육 수준
        9. 백업 파일 관리 상태
        10. 유출 사고 대응 체계
        
        [조사 대상 정보]
        - 대상 (Email/URL): {target}
        - 유입 경로: {source}
        - 발신자: {sender}
        - 사용자 컨텍스트: {context}
        
        {tech_summary}
        
        [계산된 보안 점수 (확정됨)]
        - FIXED_SCORE: {fixed_score}
        
        [외부 첩보 (네이버 검색)]
        {naver_info}
        
        [AI 분석 지침]
        1. 위 10대 기준을 바탕으로 기술적 데이터와 검색 결과를 매칭하여 분석하십시오.
        2. 점수는 반드시 위에서 제공된 FIXED_SCORE({fixed_score})를 그대로 사용하십시오. 절대로 변경하지 마십시오.
        3. 의도 분석: 궁극적인 목표가 무엇인지 (정보 탈취, 금전 갈취 등) 밝히십시오.
        {"4. 24시간 시뮬레이션: 사용자가 상호작용했을 시 24시간 내 발생할 수 있는 시나리오를 포함하십시오." if sim_24h else ""}

        [응답 설정]
        - 스타일: {ai_style} (전문가용, 친절한 설명, 경고 위주 등)
        - 분량 지침: {ai_length_instruction}

        [출력 요구사항 (JSON 필수)]
        반드시 다음 구조의 JSON으로만 응답하십시오 (마크다운 금지):
        {{
            "status": "leaked" | "warning" | "clean",
            "message": "한 줄 요약 헤드라인 (예: '🚨 위험: 피싱 사이드 확정')",
            "security_score": {fixed_score},
            "risk_factors": ["10대 기준 중 위반된 항목들 리스트"],
            "ai_analysis": "정밀 분석 리포트 (한국어). 위 '분량 지침'을 절대적으로 준수하십시오. 10대 기준을 언급하며 논리적으로 설명하십시오.",
            "is_risky": true | false
        }}
        """
        
        text = generate_content_robust(prompt)
        text = text.strip()
        # Clean up if model adds markdown code blocks
        if text.startswith('```json'):
            text = text[7:]
        if text.endswith('```'):
            text = text[:-3]
            
        import json
        ai_result = json.loads(text)
        
        status = ai_result.get('status', 'clean')
        message = ai_result.get('message', '분석 완료')
        analysis = ai_result.get('ai_analysis', '')
        
        # Mock sites if leaked for demo purposes
        sites = []
        if status in ['leaked', 'warning']:
             sites = [
                {"name": "AI Pattern Match", "date": "Real-time", "info": "High Probability Phishing/Scam"},
                {"name": "Global Threat DB", "date": "2024-12", "info": "Similar patterns reported recently"}
            ]

        return jsonify({
            "status": status,
            "sites": sites,
            "message": message,
            "security_score": ai_result.get('security_score', 50),
            "risk_factors": ai_result.get('risk_factors', []),
            "ai_analysis": analysis
        })

    except Exception as e:
        print(f"AI Error: {e}")
        return jsonify({
            "status": "warning",
            "sites": [],
            "message": "⚠️ 분석 중 오류 발생 (로컬 모드 전환)",
            "ai_analysis": "AI 서버 연결에 실패했습니다. 하지만 의심스러운 정황이 있다면 주의가 필요합니다. 절대 링크를 클릭하지 마세요."
        })

@app.route('/api/scores', methods=['GET'])
def get_scores():
    return jsonify(COMPANY_SCORES)

@app.route('/api/cleaner/scan', methods=['GET'])
def scan_files():
    files = []
    try:
        for f in os.listdir(RISK_DIR):
            files.append(f)
    except Exception as e:
        print(e)
    return jsonify({"files": files, "directory": RISK_DIR})

# Helper function for robust generation with fallback models
def generate_content_robust(prompt):
    models_to_try = [
        'gemini-2.0-flash',
        'gemini-2.5-flash',
        'gemini-2.0-flash-lite',
        'gemini-pro-latest'
    ]
    
    last_error = None
    
    for model_name in models_to_try:
        try:
            print(f"Trying model: {model_name}")
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            error_msg = str(e)
            print(f"Model {model_name} failed: {error_msg}")
            last_error = e
            
            # Check for Quota Exceeded (429) details in error message
            if "429" in error_msg or "Quota exceeded" in error_msg:
                print("Quota exceeded, waiting before retry...")
                time.sleep(2) # Wait 2 seconds before trying next model
            else:
                time.sleep(0.5)
            
            continue
            
    raise last_error

@app.route('/api/cleaner/analyze', methods=['POST'])
def analyze_file():
    if 'file' not in request.files:
        return jsonify({"message": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"message": "No selected file"}), 400

    # Save file temporarily in RISK_DIR (simulating a quarantine area)
    # In a real app, use tempfile or a dedicated secure folder
    filename = f"scan_{random.randint(1000,9999)}_{file.filename}"
    filepath = os.path.join(RISK_DIR, filename)
    file.save(filepath)

    # User Settings
    settings_raw = request.form.get('settings', '{}')
    try:
        settings = json.loads(settings_raw)
    except:
        settings = {}
        
    ai_length = settings.get('ai_length', 'medium')
    ai_style = settings.get('ai_style', 'professional')

    # Read file content (Text based only for this demo)
    content = ""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read(2000) # Read first 2000 chars
    except:
        content = "Binary or unreadable file content."

    # Analyze with Gemini
    try:
        prompt = f"""
        You are a Data Privacy Officer. Analyze the following file content for sensitive Personal Identifiable Information (PII) or security risks.
        
        File Name: {file.filename}
        Content Preview:
        {content}
        
        Check for:
        1. Social Security Numbers (RRNs) or ID numbers
        2. Credit Card numbers
        3. Parsable passwords or API keys
        4. Private contact lists (names + phones)

        [AI Response Configuration]
        - Style: {ai_style}
        - Length Limit: {AI_LENGTH_MAP.get(ai_length, AI_LENGTH_MAP['medium'])}
        
        Return a JSON response (NO markdown):
        {{
            "is_risky": true or false,
            "message": "Headline (e.g. '⚠️ 고위험 파일 탐지됨' or '✅ 안전한 파일')",
            "ai_analysis": "Detailed explanation in Korean. Adhere to Style and Length limit. List what was found (masked). E.g. '주민등록번호 패턴이 감지되었습니다.', '특이사항 없음.'"
        }}
        """
        
        text = generate_content_robust(prompt)
        text = text.strip()
        
        if text.startswith('```json'): text = text[7:]
        if text.endswith('```'): text = text[:-3]
        
        # Clean up common JSON errors if any (simple attempt)
        text = text.strip()
        
        try:
            result = json.loads(text)
        except json.JSONDecodeError:
            print(f"JSON Decode Error. Raw text: {text}")
            # Fallback if AI didn't return valid JSON
            return jsonify({
                "is_risky": True, # Assume risky if it failed to format correctly
                "message": "⚠️ 분석 형식 오류",
                "ai_analysis": f"AI 응답을 처리하는 중 오류가 발생했습니다. 원문: {text[:100]}...",
                "temp_filename": filename
            })
        
        return jsonify({
            "is_risky": result.get('is_risky', False),
            "message": result.get('message', '분석 완료'),
            "ai_analysis": result.get('ai_analysis', ''),
            "temp_filename": filename
        })

    except Exception as e:
        print(f"General Error in analyze_file: {e}")
        return jsonify({
            "message": "Analysis failed", 
            "is_risky": False, 
            "ai_analysis": f"Error during AI scan: {str(e)}",
            "temp_filename": filename
        })

@app.route('/api/cleaner/delete', methods=['POST'])
def delete_file():
    data = request.json
    filename = data.get('filename')
    is_temp = data.get('is_temp', False)
    
    if not filename:
        return jsonify({"success": False, "message": "Filename missing"})
    
    # Security check: only allow deletion in RISK_DIR
    if '..' in filename or '/' in filename or '\\' in filename:
        return jsonify({"success": False, "message": "Invalid filename"})

    filepath = os.path.join(RISK_DIR, filename)
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
            msg = "파일이 영구적으로 안전하게 삭제(Wipe)되었습니다." if is_temp else f"{filename} 삭제 완료"
            return jsonify({"success": True, "message": msg})
        else:
            return jsonify({"success": False, "message": "File not found"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})

@app.route('/api/cleaner/analyze_local', methods=['POST'])
def analyze_local_file():
    data = request.json
    filepath = data.get('filepath')
    
    if not filepath:
        return jsonify({"message": "File path is required"}), 400
        
    # Basic normalization
    filepath = filepath.strip('"').strip("'")
    
    if not os.path.exists(filepath):
        return jsonify({"message": "File not found at specified path"}), 404
        
    if not os.path.isfile(filepath):
        return jsonify({"message": "Path is not a file"}), 400

    # User Settings
    settings = data.get('settings', {})
    ai_length = settings.get('ai_length', 'medium')
    ai_style = settings.get('ai_style', 'professional')

    # Read file content
    content = ""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read(2000) 
    except:
        content = "Binary or unreadable file content."

    # Reuse the same AI Logic (duplicated slightly for safety, or we could refactor)
    try:
        prompt = f"""
        You are a Data Privacy Officer. Analyze the following file content for sensitive Personal Identifiable Information (PII) or security risks.
        
        File Name: {os.path.basename(filepath)}
        Content Preview:
        {content}
        
        Check for:
        1. Social Security Numbers (RRNs) or ID numbers
        2. Credit Card numbers
        3. Parsable passwords or API keys
        4. Private contact lists (names + phones)

        [AI Response Configuration]
        - Style: {ai_style}
        - Length Limit: {AI_LENGTH_MAP.get(ai_length, AI_LENGTH_MAP['medium'])}
        
        Return a JSON response (NO markdown):
        {{
            "is_risky": true or false,
            "message": "Headline (e.g. '⚠️ 고위험 파일 탐지됨' or '✅ 안전한 파일')",
            "ai_analysis": "Detailed explanation in Korean. Adhere to Style and Length limit. List what was found (masked). E.g. '주민등록번호 패턴이 감지되었습니다.', '특이사항 없음.'"
        }}
        """
        
        text = generate_content_robust(prompt)
        text = text.strip()
        
        if text.startswith('```json'): text = text[7:]
        if text.endswith('```'): text = text[:-3]
        
        try:
            result = json.loads(text)
        except json.JSONDecodeError:
             return jsonify({
                "is_risky": True,
                "message": "⚠️ 분석 형식 오류",
                "ai_analysis": f"AI 응답 처리 오류: {text[:100]}...",
                "filepath": filepath,
                "is_local": True
            })
        
        return jsonify({
            "is_risky": result.get('is_risky', False),
            "message": result.get('message', '분석 완료'),
            "ai_analysis": result.get('ai_analysis', ''),
            "filepath": filepath,
            "is_local": True
        })

    except Exception as e:
        print(f"General Error in analyze_local: {e}")
        return jsonify({
            "message": "Analysis failed", 
            "is_risky": False, 
            "ai_analysis": f"Error: {str(e)}",
            "filepath": filepath,
            "is_local": True
        })

@app.route('/api/cleaner/delete_local', methods=['POST'])
def delete_local_file():
    data = request.json
    filepath = data.get('filepath')
    
    if not filepath:
        return jsonify({"success": False, "message": "File path missing"})
        
    # Basic normalization
    filepath = filepath.strip('"').strip("'")
    
    try:
        if os.path.exists(filepath) and os.path.isfile(filepath):
            os.remove(filepath)
            return jsonify({"success": True, "message": f"{os.path.basename(filepath)} 영구 삭제 완료"})
        else:
            return jsonify({"success": False, "message": "File not found or access denied"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
