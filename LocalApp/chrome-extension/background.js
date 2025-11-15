chrome.runtime.onInstalled.addListener(() => {
    console.log('YT Insights Pro extension installed successfully!');
});

chrome.action.onClicked.addListener((tab) => {
    if (tab.url.includes('youtube.com')) {
        chrome.tabs.sendMessage(tab.id, { action: 'extractData' });
    }
});
