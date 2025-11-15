import requests
import time
import pandas as pd
from models import SearchHistory
from app import db

class YouTubeService:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://www.googleapis.com/youtube/v3"
    
    def search_videos(self, query, max_results=50, user_id=None, filter_views=None, filter_likes=None, filter_comments=None):
        all_videos = []
        next_page_token = None
        fetched_count = 0
        target_results = int(max_results) if max_results else 500
        
        video_ids_batch = []
        channel_ids_batch = set()
        video_metadata = {}
        
        while fetched_count < target_results:
            per_page = min(50, target_results - fetched_count)
            
            search_url = f"{self.base_url}/search"
            params = {
                'part': 'snippet',
                'maxResults': per_page,
                'type': 'video',
                'q': query,
                'key': self.api_key
            }
            
            if next_page_token:
                params['pageToken'] = next_page_token
            
            try:
                response = requests.get(search_url, params=params, timeout=10)
                response.raise_for_status()
                data = response.json()
            except Exception as e:
                print(f"[Search API] Error: {e}")
                break
            
            for item in data.get('items', []):
                if item['id'].get('kind') != 'youtube#video':
                    continue
                
                video_id = item['id']['videoId']
                snippet = item['snippet']
                
                video_ids_batch.append(video_id)
                channel_ids_batch.add(snippet['channelId'])
                
                video_metadata[video_id] = {
                    'title': snippet['title'],
                    'description': snippet.get('description', ''),
                    'channel_title': snippet['channelTitle'],
                    'channel_id': snippet['channelId'],
                    'published_at': snippet['publishedAt'],
                    'thumbnail': snippet['thumbnails'].get('high', {}).get('url', ''),
                }
                
                fetched_count += 1
            
            next_page_token = data.get('nextPageToken')
            
            if not next_page_token or fetched_count >= target_results:
                break
        
        video_stats_map = self._get_video_stats_batch(video_ids_batch)
        channel_stats_map = self._get_channel_stats_batch(list(channel_ids_batch))
        
        for video_id in video_ids_batch:
            metadata = video_metadata[video_id]
            stats = video_stats_map.get(video_id, {})
            channel_stats = channel_stats_map.get(metadata['channel_id'], {})
            
            views = self._parse_int(stats.get('viewCount', 0))
            likes = self._parse_int(stats.get('likeCount', 0))
            comments = self._parse_int(stats.get('commentCount', 0))
            subscribers = self._parse_int(channel_stats.get('subscriberCount', 0))
            
            if filter_views and views < int(filter_views):
                continue
            if filter_likes and likes < int(filter_likes):
                continue
            if filter_comments and comments < int(filter_comments):
                continue
            
            engagement = likes + comments
            engagement_rate = (engagement / views * 100) if views > 0 else 0
            
            video_data = {
                'video_id': video_id,
                'title': metadata['title'],
                'description': metadata['description'],
                'channel_title': metadata['channel_title'],
                'channel_id': metadata['channel_id'],
                'published_at': metadata['published_at'],
                'thumbnail': metadata['thumbnail'],
                'video_url': f'https://www.youtube.com/watch?v={video_id}',
                'views': views,
                'likes': likes,
                'comments': comments,
                'subscribers': subscribers,
                'total_videos': channel_stats.get('videoCount', 'N/A'),
                'engagement': engagement,
                'engagement_rate': round(engagement_rate, 2),
                'embed_url': f'https://www.youtube.com/embed/{video_id}'
            }
            all_videos.append(video_data)
        
        if user_id:
            history = SearchHistory(user_id=user_id, query=query, results_count=len(all_videos))
            db.session.add(history)
            db.session.commit()
        
        insights = self._generate_ai_insights(all_videos)
        
        return {
            'videos': all_videos,
            'total': len(all_videos),
            'insights': insights
        }
    
    def _get_video_stats_batch(self, video_ids):
        if not video_ids:
            return {}
        
        stats_map = {}
        
        for i in range(0, len(video_ids), 50):
            batch = video_ids[i:i+50]
            video_ids_str = ','.join(batch)
            
            stats_url = f"{self.base_url}/videos"
            params = {
                'part': 'statistics',
                'id': video_ids_str,
                'key': self.api_key
            }
            
            try:
                response = requests.get(stats_url, params=params, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    for item in data.get('items', []):
                        video_id = item['id']
                        stats_map[video_id] = item.get('statistics', {})
                time.sleep(0.1)
            except Exception as e:
                print(f"[Batch Video Stats] Error: {e}")
        
        return stats_map
    
    def _get_channel_stats_batch(self, channel_ids):
        if not channel_ids:
            return {}
        
        stats_map = {}
        
        for i in range(0, len(channel_ids), 50):
            batch = channel_ids[i:i+50]
            channel_ids_str = ','.join(batch)
            
            channel_url = f"{self.base_url}/channels"
            params = {
                'part': 'statistics',
                'id': channel_ids_str,
                'key': self.api_key
            }
            
            try:
                response = requests.get(channel_url, params=params, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    for item in data.get('items', []):
                        channel_id = item['id']
                        stats_map[channel_id] = item.get('statistics', {})
                time.sleep(0.1)
            except Exception as e:
                print(f"[Batch Channel Stats] Error: {e}")
        
        return stats_map
    
    def _parse_int(self, value):
        try:
            return int(value)
        except:
            return 0
    
    def _generate_ai_insights(self, videos):
        if not videos:
            return []
        
        insights = []
        
        total_views = sum(v['views'] for v in videos)
        total_likes = sum(v['likes'] for v in videos)
        total_comments = sum(v['comments'] for v in videos)
        avg_views = total_views / len(videos) if videos else 0
        avg_engagement_rate = sum(v['engagement_rate'] for v in videos) / len(videos) if videos else 0
        
        insights.append(f"📊 Analyzed {len(videos)} videos with a combined {self._format_number(total_views)} views")
        insights.append(f"💚 Average engagement rate: {avg_engagement_rate:.2f}% (Likes + Comments / Views)")
        insights.append(f"🎯 Average views per video: {self._format_number(int(avg_views))}")
        
        if videos:
            top_video = max(videos, key=lambda x: x['engagement_rate'])
            insights.append(f"🏆 Top performing video: '{top_video['title'][:50]}...' with {top_video['engagement_rate']:.2f}% engagement")
        
        high_engagement = [v for v in videos if v['engagement_rate'] > avg_engagement_rate]
        if high_engagement:
            insights.append(f"⭐ {len(high_engagement)} videos ({len(high_engagement)/len(videos)*100:.0f}%) have above-average engagement")
        
        subscriber_ranges = {
            'micro': sum(1 for v in videos if v['subscribers'] < 10000),
            'mid-tier': sum(1 for v in videos if 10000 <= v['subscribers'] < 100000),
            'large': sum(1 for v in videos if v['subscribers'] >= 100000)
        }
        
        dominant_tier = max(subscriber_ranges, key=lambda k: subscriber_ranges[k])
        insights.append(f"📈 Channel distribution: {subscriber_ranges['micro']} micro, {subscriber_ranges['mid-tier']} mid-tier, {subscriber_ranges['large']} large channels")
        insights.append(f"💡 Best opportunity: Focus on {dominant_tier} influencers for maximum reach/cost ratio")
        
        if total_comments > 0:
            comment_rate = (total_comments / total_views * 100) if total_views > 0 else 0
            insights.append(f"💬 Comment rate: {comment_rate:.3f}% - {'High audience engagement!' if comment_rate > 0.5 else 'Consider more engaging content'}")
        
        return insights
    
    def _format_number(self, num):
        if num >= 1_000_000:
            return f"{num/1_000_000:.1f}M"
        elif num >= 1_000:
            return f"{num/1_000:.1f}K"
        return str(num)
    
    def export_to_csv(self, videos):
        df = pd.DataFrame(videos)
        return df.to_csv(index=False, sep=';')
