let extractedData = [];

document.getElementById('extractBtn').addEventListener('click', async () => {
    const statusEl = document.getElementById('status');
    statusEl.innerHTML = '<p style="color: #f5c518;">⏳ Extracting leads...</p>';
    
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    
    if (!tab.url.includes('youtube.com')) {
        statusEl.innerHTML = '<p style="color: #e50914;">❌ Please navigate to YouTube first</p>';
        return;
    }
    
    chrome.tabs.sendMessage(tab.id, { action: 'extractData' }, (response) => {
        if (chrome.runtime.lastError) {
            statusEl.innerHTML = '<p style="color: #e50914;">❌ Error: Please refresh the YouTube page</p>';
            return;
        }
        
        if (response && response.videos) {
            extractedData = response.videos;
            displayResults(extractedData);
            statusEl.innerHTML = '<p style="color: #10b981;">✅ Data extracted successfully!</p>';
        } else {
            statusEl.innerHTML = '<p style="color: #e50914;">❌ No videos found on this page</p>';
        }
    });
});

document.getElementById('downloadBtn').addEventListener('click', () => {
    if (extractedData.length === 0) return;
    
    const csv = convertToCSV(extractedData);
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `youtube_leads_${Date.now()}.csv`;
    a.click();
    URL.revokeObjectURL(url);
});

function displayResults(videos) {
    document.getElementById('results').style.display = 'block';
    document.getElementById('downloadBtn').style.display = 'block';
    document.getElementById('videoCount').querySelector('.stat-value').textContent = videos.length;
    
    const listEl = document.getElementById('videoList');
    listEl.innerHTML = videos.slice(0, 5).map(v => `
        <div class="video-item">
            <div class="video-title">${v.title}</div>
            <div class="video-meta">${v.channel} • ${v.views} views</div>
        </div>
    `).join('');
    
    if (videos.length > 5) {
        listEl.innerHTML += `<p style="text-align: center; color: #808080; margin-top: 1rem;">+${videos.length - 5} more videos</p>`;
    }
}

function convertToCSV(data) {
    const headers = ['Title', 'Channel', 'Video URL', 'Channel URL', 'Views', 'Upload Date'];
    const rows = data.map(v => [
        escapeCSV(v.title),
        escapeCSV(v.channel),
        v.videoUrl,
        v.channelUrl,
        v.views,
        v.uploadDate
    ]);
    
    const csvContent = [
        headers.join(';'),
        ...rows.map(row => row.join(';'))
    ].join('\n');
    
    return csvContent;
}

function escapeCSV(str) {
    if (str.includes(';') || str.includes('"') || str.includes('\n')) {
        return `"${str.replace(/"/g, '""')}"`;
    }
    return str;
}
