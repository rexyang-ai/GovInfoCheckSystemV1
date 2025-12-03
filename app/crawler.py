import requests
from bs4 import BeautifulSoup
import urllib.parse
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BaiduCrawler:
    def __init__(self):
        self.base_url = "https://www.baidu.com/s"
        self.headers = {
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
            "Accept-Language": "zh-CN",
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Host": "www.baidu.com",
            "Pragma": "no-cache",
            "Sec-Ch-Ua": '"Not)A;Brand";v="24", "Chromium";v="116"',
            "Sec-Ch-Ua-Mobile": "?0",
            "Sec-Ch-Ua-Platform": '"Windows"',
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-User": "?1",
            "Upgrade-Insecure-Requests": "1",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36"
        }

    def _parse(self, soup):
        results = []
        news_items = soup.find_all('div', class_='result-op')
        if not news_items:
            titles = soup.find_all('h3', class_='news-title_1YtI1')
            if titles:
                news_items = [t.find_parent('div', class_='result-op') or t.parent for t in titles]
        if not news_items:
            potential_containers = soup.find_all('div', class_='c-container')
            if potential_containers:
                news_items = potential_containers
        if not news_items:
            news_items = soup.select('.result-op')
        for item in news_items:
            try:
                title_elem = item.find('h3', class_='news-title_1YtI1')
                if not title_elem:
                    title_elem = item.find('h3')
                title = title_elem.get_text(strip=True) if title_elem else "无标题"
                link_elem = title_elem.find('a') if title_elem else None
                original_url = link_elem['href'] if link_elem else ""
                summary_elem = item.find('span', class_='c-font-normal-three')
                if not summary_elem:
                    summary_elem = item.find('div', class_='c-span18')
                if not summary_elem:
                    summary_elem = item.find('div', class_='c-font-normal-three')
                summary = summary_elem.get_text(strip=True) if summary_elem else ""
                source_elem = item.find('a', class_='c-color-gray')
                if not source_elem:
                    source_elem = item.find('span', class_='c-color-gray')
                source = source_elem.get_text(strip=True) if source_elem else "未知来源"
                img_elem = item.find('img', class_='c-img')
                if not img_elem:
                    img_container = item.find('div', class_='c-img-border')
                    if img_container:
                        img_elem = img_container.find('img')
                cover = img_elem['src'] if img_elem else ""
                results.append({
                    "标题": title,
                    "概要": summary,
                    "封面": cover,
                    "原始URL": original_url,
                    "来源": source
                })
            except Exception as e:
                logger.error(f"Error parsing item: {e}")
                continue
        return results

    def crawl(self, keyword, limit=30, max_pages=5):
        try:
            all_results = []
            seen = set()
            last_text = ""
            for page_index in range(max_pages):
                pn = page_index * 10
                params = {
                    "rtt": "1",
                    "bsst": "1",
                    "cl": "2",
                    "tn": "news",
                    "rsv_dl": "ns_pc",
                    "word": keyword,
                    "pn": pn
                }
                response = requests.get(self.base_url, headers=self.headers, params=params, timeout=10)
                response.raise_for_status()
                last_text = response.text
                soup = BeautifulSoup(response.text, 'html.parser')
                page_items = self._parse(soup)
                for it in page_items:
                    key = it.get("原始URL") or (it.get("标题", "") + it.get("来源", ""))
                    if key in seen:
                        continue
                    seen.add(key)
                    all_results.append(it)
                    if len(all_results) >= limit:
                        break
                if len(all_results) >= limit:
                    break
            if not all_results and last_text:
                with open('debug_response.html', 'w', encoding='utf-8') as f:
                    f.write(last_text)
                logger.warning("No results found. Page structure might have changed. Saved response to debug_response.html")
            return all_results[:limit]
        except requests.RequestException as e:
            logger.error(f"Request failed: {e}")
            return []

# Simple test if run directly
if __name__ == "__main__":
    crawler = BaiduCrawler()
    data = crawler.crawl("西昌")
    for item in data:
        print(item)
