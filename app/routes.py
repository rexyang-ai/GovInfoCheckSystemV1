from flask import Blueprint, render_template, request, jsonify
from app.crawler import BaiduCrawler

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    return render_template('index.html')

@bp.route('/api/crawl')
def api_crawl():
    q = request.args.get('q', '').strip()
    limit_arg = request.args.get('limit', '30')
    pages_arg = request.args.get('max_pages', '5')
    try:
        limit = int(limit_arg)
    except Exception:
        limit = 30
    try:
        max_pages = int(pages_arg)
    except Exception:
        max_pages = 5
    if limit <= 0:
        limit = 1
    if max_pages <= 0:
        max_pages = 1
    crawler = BaiduCrawler()
    data = crawler.crawl(q, limit=limit, max_pages=max_pages) if q else []
    return jsonify(data)
