//*****SETTINGS*****
//where the webhook url lives in the browser, messaging reads it from the same spot
export const WEBHOOK_URL_KEY = "webhook_url";

const webhook_input = document.getElementById("webhook-url");

const saved_note = document.getElementById("saved-note");

const reply_url = document.getElementById("reply-url");


//*****TIMINGS*****
//the saved note fades out over this
const SAVED_FADE_MS = 1600;


//*****LOAD AND SAVE*****
//fills the settings page when it opens, the saved webhook url and the sites own reply webhook
export function load_settings(){
    const webhook_url = localStorage.getItem(WEBHOOK_URL_KEY);

    if(webhook_url !== null){
        webhook_input.value = webhook_url;
    }

    reply_url.textContent = location.origin + "/api/webhook";
}

//saves the webhook url, the browser already checked it reads like a url
export function save_settings(event){
    event.preventDefault();

    localStorage.setItem(WEBHOOK_URL_KEY, webhook_input.value.trim());

    //saved note flashes then fades, a second save starts it over
    saved_note.animate([{"opacity": 1}, {"opacity": 0}], {"duration": SAVED_FADE_MS, "easing": "ease-in"});
}
