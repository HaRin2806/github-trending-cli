import argparse
import requests
import sys
from datetime import datetime, timedelta, timezone

#Xử lý thời gian
def get_start_date(duration):
    now = datetime.now(timezone.utc)
    if duration == 'day':
        delta = timedelta(days=1)
    elif duration == 'week':
        delta = timedelta(days=7)
    elif duration == 'month':
        delta = timedelta(days=30)
    elif duration == 'year':
        delta = timedelta(days=365)
    else:
        delta = timedelta(days=7)
        
    return (now - delta).strftime('%Y-%m-%d')

#Giao tiếp với Github API
def fetch_trending_repos(duration, limit):
    #Gọi github search api để lấy các repo nhiều star nhất
    date_str = get_start_date(duration)
    
    #URL tìm kiếm repo tạo sau ngày date_str, sx theo số sao giảm dần
    url = "https://api.github.com/search/repositories"
    query = f"stars:>500 pushed:>{date_str}"
    
    params = {
        'q': query,
        'sort': 'stars',
        'order': 'desc',
        'per_page': limit
    }
    
    headers = {
        'Accept': 'application/vnd.github.v3+json'
    }
    
    try:
        #Thực hiện request
        response = requests.get(url, params=params, headers=headers, timeout=10)
        #Bắt lỗi nếu http status code kp 2xx
        response.raise_for_status()
        data = response.json()
        return data.get('items', [])
    
    except requests.exceptions.HTTPError as errh:
        print(f"Lỗi HTTP: {errh}")
        
    except requests.exceptions.ConnectionError:
        print("Lỗi mạng")
        
    except requests.exceptions.Timeout:
        print("Lỗi API phản hồi quá chậm")
        
    except requests.exceptions.RequestException as err:
        print("Đã xảy ra lỗi: {err}")
        
    sys.exit(1)
    
#Format dl đầu ra
def display_repos(repos):
    #Hiển thị danh sách repository dưới dạng trên terminal
    if not repos:
        print("Không tìm thấy repo nào trong khoảng thời gian này.")
        return
    
    print(f"{'Repository Name':<35} | {'Stars':<8} | {'Language':<15} | {'Description'}")
    print("-"*30)
    
    for repo in repos:
        #Cắt ngắn chuỗi nếu quá dài
        name = repo.get('full_name', 'N/A')[:33]
        stars = repo.get('stargazers_count', 0)
        lang = repo.get('language') or 'N/A'
        
        desc = repo.get('description') or 'No description provided'
        desc = desc[:45] + '...' if len(desc) > 45 else desc
        
        print(f"{name:<35} | {stars:<8} | {lang:<15} | {desc}")
    print("-"*30)
    
#Thiết lập command-line arguments
def main():
    parse = argparse.ArgumentParser(
        description="CLI Tool to fetch trending GitHub repositories",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    #Định nghĩa flags
    parse.add_argument(
        '--duration',
        choices=['day', 'week', 'month','year'],
        default='week',
        help="Khoảng thời gian lọc trending"
    )
    
    parse.add_argument(
        '--limit',
        type=int,
        default=10,
        help="Số lượng repo hiển thị"
    )
    
    args = parse.parse_args()
    
    print(f"Đang lấy danh sách Top {args.limit} trending repo trong {args.duration} qua...\n")
    
    repos = fetch_trending_repos(args.duration, args.limit)
    display_repos(repos)
    
if __name__ == '__main__':
    main()