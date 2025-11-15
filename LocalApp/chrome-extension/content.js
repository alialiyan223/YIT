chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === 'extractData') {
        const videos = extractYouTubeData();
        sendResponse({ videos });
    }
    return true;
});

function extractYouTubeData() {
    const videoElements = document.querySelectorAll('ytd-video-renderer, ytd-grid-video-renderer');
    const videos = [];
    
    videoElements.forEach((element, index) => {
        try {
            const titleElement = element.querySelector('#video-title');
            const channelElement = element.querySelector('#channel-name a, #text-container a');
            const metadataElement = element.querySelector('#metadata-line span');
            
            if (!titleElement) return;
            
            const title = titleElement.getAttribute('title') || titleElement.textContent.trim();
            const videoUrl = titleElement.getAttribute('href');
            const channel = channelElement ? channelElement.textContent.trim() : 'Unknown';
            const channelUrl = channelElement ? channelElement.getAttribute('href') : '';
            
            let views = 'N/A';
            let uploadDate = 'N/A';
            
            const metadataSpans = element.querySelectorAll('#metadata-line span');
            if (metadataSpans.length > 0) {
                views = metadataSpans[0].textContent.trim();
            }
            if (metadataSpans.length > 1) {
                uploadDate = metadataSpans[1].textContent.trim();
            }
            
            videos.push({
                title,
                channel,
                videoUrl: videoUrl ? `https://www.youtube.com${videoUrl.split('&')[0]}` : '',
                channelUrl: channelUrl ? `https://www.youtube.com${channelUrl}` : '',
                views,
                uploadDate
            });
        } catch (error) {
            console.error('Error extracting video data:', error);
        }
    });
    
    return videos;
}

const extractBtn = document.createElement('button');
extractBtn.id = 'yt-insights-extract-btn';
extractBtn.innerHTML = '📊 Extract Leads';
extractBtn.style.cssText = `
    position: fixed;
    bottom: 20px;
    right: 20px;
    z-index: 9999;
    background: #e50914;
    color: white;
    border: none;
    padding: 12px 24px;
    border-radius: 6px;
    font-weight: 700;
    font-size: 14px;
    cursor: pointer;
    box-shadow: 0 4px 12px rgba(229, 9, 20, 0.4);
    transition: all 0.3s ease;
`;

extractBtn.addEventListener('mouseover', () => {
    extractBtn.style.transform = 'scale(1.05)';
    extractBtn.style.boxShadow = '0 6px 16px rgba(229, 9, 20, 0.6)';
});

extractBtn.addEventListener('mouseout', () => {
    extractBtn.style.transform = 'scale(1)';
    extractBtn.style.boxShadow = '0 4px 12px rgba(229, 9, 20, 0.4)';
});

extractBtn.addEventListener('click', () => {
    const videos = extractYouTubeData();
    console.log('Extracted videos:', videos);
    alert(`Extracted ${videos.length} videos! Click the extension icon to download CSV.`);
});

if (window.location.hostname.includes('youtube.com')) {
    document.body.appendChild(extractBtn);
}
