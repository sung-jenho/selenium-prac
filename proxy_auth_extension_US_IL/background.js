chrome.webRequest.onAuthRequired.addListener(
    function(details) {
        return {
            authCredentials: {
                username: "pcc-autocapture_area-US_state-Illinois_session-AyT7iQgxXP_life-15",
                password: "UWVsCypdYke5GKf4"
            }
        };
    },
    {urls: ["<all_urls>"]},
    ['blocking']
);
