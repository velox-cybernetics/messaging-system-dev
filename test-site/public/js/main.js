//*****IMPORTS*****
import * as examples from "./examples.js";
import * as messaging from "./messaging.js";
import * as scripts from "./scripts.js";
import * as settings from "./settings.js";
import * as testing from "./testing.js";


//*****PAGE PARTS*****
//only the ones up top, the example box has its own tabs
const tab_buttons = document.querySelectorAll(".top-bar .tab");

const panels = document.querySelectorAll(".panel");


//*****TABS*****
//shows the page of the clicked tab and hides the others
function show_tab(event){
    const picked = event.currentTarget.dataset.tab;

    examples.stop_picking();

    for(let i = 0; i < tab_buttons.length; i++){
        const is_picked = tab_buttons[i].dataset.tab === picked;

        tab_buttons[i].classList.toggle("is-active", is_picked);

        tab_buttons[i].setAttribute("aria-selected", String(is_picked));
    }

    for(let i = 0; i < panels.length; i++){
        panels[i].hidden = panels[i].id !== picked + "-panel";
    }
}


//*****START*****
//this pages conversation id goes up top so it can be found in the system logs
document.getElementById("conversation-id").textContent = messaging.CONVERSATION_ID;

//saved webhook url back in its box
settings.load_settings();


//*****BUTTONS*****
for(let i = 0; i < tab_buttons.length; i++){
    tab_buttons[i].addEventListener("click", show_tab);
}

document.getElementById("attach-button").addEventListener("click", messaging.open_file_picker);

document.getElementById("file-input").addEventListener("change", messaging.add_files);

document.getElementById("tray").addEventListener("click", messaging.remove_file);

document.getElementById("compose-text").addEventListener("keydown", messaging.send_on_enter);

document.getElementById("compose-form").addEventListener("submit", messaging.send_message);

document.getElementById("settings-form").addEventListener("submit", settings.save_settings);


//*****RESET AND EXAMPLES*****
//picking stops first, theres nothing left to pick after a reset
document.getElementById("reset-button").addEventListener("click", examples.stop_picking);

document.getElementById("reset-button").addEventListener("click", messaging.reset_conversation);

document.getElementById("example-button").addEventListener("click", examples.pick_from_messaging);

document.getElementById("thread").addEventListener("click", examples.pick_response);

//typing or picking anything in the box redraws the example
document.getElementById("example-page").addEventListener("input", examples.show_example);

document.getElementById("example-output").addEventListener("click", examples.push_example);

document.getElementById("example-close").addEventListener("click", examples.close_box);

document.getElementById("box-tabs").addEventListener("click", examples.show_box_page);

document.getElementById("rule-page").addEventListener("input", examples.show_rule);

document.getElementById("rule-copy").addEventListener("click", examples.copy_example);


//*****TESTING*****
document.getElementById("script-button").addEventListener("click", scripts.open_script_picker);

document.getElementById("script-input").addEventListener("change", scripts.add_scripts);

document.getElementById("script-tray").addEventListener("click", scripts.remove_script);

document.getElementById("test-menu").addEventListener("submit", testing.run_tests);

document.getElementById("test-tabs").addEventListener("click", testing.pick_test);

document.getElementById("hil-list").addEventListener("click", testing.show_hil);

document.getElementById("kill-button").addEventListener("click", testing.kill_test);

document.getElementById("test-example-button").addEventListener("click", testing.pick_from_test);

document.getElementById("test-threads").addEventListener("click", examples.pick_response);


//*****REPLY STREAM*****
//system replies come down this line, the browser reconnects by itself whenever it drops
const reply_stream = new EventSource("/api/stream?id=" + messaging.CONVERSATION_ID);

reply_stream.addEventListener("open", messaging.show_stream_state);

reply_stream.addEventListener("error", messaging.show_stream_state);

reply_stream.addEventListener("message", messaging.show_reply);
