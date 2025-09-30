# app.py
from flask import Flask, render_template, request, jsonify, send_from_directory
import threading
import os
import logging
from media_processor import MediaProcessor
from analyzer_engine import AnalysisEngine
from dataclasses import asdict

logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

media_processor = MediaProcessor()
analysis_engine = AnalysisEngine(media_processor)

analysis_job = {
    "is_running": False,
    "progress": [],
    "result": None,
    "thread": None
}

def analysis_worker(url, media, thumbnail_url=None):
    def update_status(message):
        analysis_job["progress"].append(message)
        print(message)
    
    try:
        # 분석 전 다운로드 폴더 정리
        for f in os.listdir('downloads'): os.remove(os.path.join('downloads', f))
        
        # ⭐ thumbnail_url 전달
        result_obj = analysis_engine.run_single_article_analysis(
            url, media, update_status, thumbnail_url=thumbnail_url
        )
        analysis_job["result"] = asdict(result_obj)
    except Exception as e:
        analysis_job["result"] = {"error": str(e)}
        print(f"분석 작업 오류: {e}")
    finally:
        analysis_job["is_running"] = False

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/get-news-list', methods=['POST'])
def get_news_list():
    media = request.json.get('media')
    try:
        articles = analysis_engine.get_latest_news_list(media)
        return jsonify({"articles": articles})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/start-analysis', methods=['POST'])
def start_analysis():
    if analysis_job["is_running"]:
        return jsonify({"error": "이미 분석이 진행 중입니다."}), 400

    url = request.json.get('url')
    media = request.json.get('media')
    thumbnail_url = request.json.get('thumbnail_url')  # ⭐ 추가

    if not url or not media:
        return jsonify({"error": "URL과 언론사 정보가 필요합니다."}), 400

    analysis_job.update({"is_running": True, "progress": [], "result": None})


    # ⭐ thumbnail_url 전달
    thread = threading.Thread(
        target=analysis_worker, 
        args=(url, media, thumbnail_url)  # ⭐ 3개 인자
    )
    thread.start()
    analysis_job["thread"] = thread
    
    return jsonify({"message": "분석을 시작했습니다."})

@app.route('/get-status')
def get_status():
    return jsonify({
        "is_running": analysis_job["is_running"],
        "progress": analysis_job["progress"],
        "result": analysis_job["result"]
    })

@app.route('/search-news', methods=['POST'])
def search_news():
    """키워드/날짜로 뉴스 검색"""
    data = request.json
    media = data.get('media', 'kbs')
    query = data.get('query')  # 키워드 (선택)
    # ⭐ 프론트엔드와 파라미터 이름 일치시킴 (카멜케이스)
    start_date = data.get('startDate')  # YYYYMMDD (선택)
    end_date = data.get('endDate')  # YYYYMMDD (선택)
    max_articles = data.get('max_articles', 20)
    
    try:
        # KbsScraper 가져오기
        from analyzer_engine import SCRAPER_MAP
        scraper = SCRAPER_MAP.get(media.lower())
        
        if not scraper:
            return jsonify({"error": f"지원하지 않는 언론사: {media}"}), 400
        
        # 검색 실행
        articles = scraper.search_articles(
            query=query if query else None,
            start_date=start_date if start_date else None,
            end_date=end_date if end_date else None,
            max_articles=max_articles
        )
        
        return jsonify({"articles": articles, "count": len(articles)})
        
    except Exception as e:
        logger.error(f"검색 실패: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/downloads/<filename>')
def downloaded_file(filename):
    return send_from_directory('downloads', filename)

if __name__ == '__main__':
    if not os.path.exists('downloads'): os.makedirs('downloads')
    app.run(debug=True, host='0.0.0.0', port=5001)