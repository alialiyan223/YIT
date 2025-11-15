from flask import session, render_template, request, redirect, url_for, jsonify
from flask_login import current_user
from app import app, db
from replit_auth import require_login, require_admin, make_replit_blueprint
from models import User, SearchHistory
from youtube_service import YouTubeService
import os

app.register_blueprint(make_replit_blueprint(), url_prefix="/auth")

@app.before_request
def make_session_permanent():
    session.permanent = True

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('landing.html')

@app.route('/pricing')
def pricing():
    return render_template('pricing.html')

@app.route('/terms')
def terms():
    return render_template('terms.html')

@app.route('/privacy')
def privacy():
    return render_template('privacy.html')

@app.route('/dashboard')
@require_login
def dashboard():
    user = current_user
    recent_searches = db.session.query(SearchHistory).filter_by(user_id=user.id).order_by(SearchHistory.created_at.desc()).limit(5).all()
    return render_template('dashboard.html', user=user, recent_searches=recent_searches)

@app.route('/search', methods=['GET', 'POST'])
@require_login
def search():
    if request.method == 'POST':
        query = request.form.get('query')
        max_results = request.form.get('max_results', 50)
        filter_views = request.form.get('filter_views')
        filter_likes = request.form.get('filter_likes')
        filter_comments = request.form.get('filter_comments')
        
        if not current_user.youtube_api_key:
            return render_template('search.html', error="Please configure your YouTube API key in settings first.")
        
        youtube = YouTubeService(current_user.youtube_api_key)
        results = youtube.search_videos(
            query, max_results, current_user.id,
            filter_views=filter_views,
            filter_likes=filter_likes,
            filter_comments=filter_comments
        )
        
        if 'error' in results:
            return render_template('search.html', error=results['error'])
        
        return render_template('results.html', 
                             query=query, 
                             results=results['videos'], 
                             total=results['total'],
                             insights=results.get('insights', []))
    
    return render_template('search.html')

@app.route('/settings', methods=['GET', 'POST'])
@require_login
def settings():
    if request.method == 'POST':
        api_key = request.form.get('youtube_api_key')
        current_user.youtube_api_key = api_key
        db.session.commit()
        return render_template('settings.html', success="API key saved successfully!")
    
    return render_template('settings.html', user=current_user)

@app.route('/admin')
@require_admin
def admin_dashboard():
    users = db.session.query(User).all()
    total_searches = db.session.query(SearchHistory).count()
    return render_template('admin/dashboard.html', users=users, total_searches=total_searches)

@app.route('/admin/users')
@require_admin
def admin_users():
    users = db.session.query(User).order_by(User.created_at.desc()).all()
    return render_template('admin/users.html', users=users)

@app.route('/admin/user/<user_id>/toggle-admin', methods=['POST'])
@require_admin
def toggle_admin(user_id):
    user = db.session.query(User).filter_by(id=user_id).first()
    if user:
        user.is_admin = not user.is_admin
        db.session.commit()
    return redirect(url_for('admin_users'))

@app.route('/api/ai-chat', methods=['POST'])
@require_login
def ai_chat():
    message = request.json.get('message', '')
    return jsonify({
        'response': f"AI Assistant: I received your message about '{message}'. AI features coming soon!",
        'suggestions': ['Search for tech videos', 'Find trending content', 'Analyze channel growth']
    })

@app.route('/api/export-csv', methods=['POST'])
@require_login
def export_csv():
    from flask import Response
    videos = request.json.get('videos', [])
    
    if not current_user.youtube_api_key:
        return jsonify({'error': 'API key not configured'}), 400
    
    youtube = YouTubeService(current_user.youtube_api_key)
    csv_data = youtube.export_to_csv(videos)
    
    return Response(
        csv_data,
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=youtube_leads.csv'}
    )
