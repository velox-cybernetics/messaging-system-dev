//*****IMPORTS*****
import * as examples from "./examples.js";
import * as messaging from "./messaging.js";
import * as scripts from "./scripts.js";
import * as settings from "./settings.js";


//*****PAGE PARTS*****
const test_tabs = document.getElementById("test-tabs");

const menu_tab = document.getElementById("menu-tab");

const test_menu = document.getElementById("test-menu");

const menu_note = document.getElementById("menu-note");

const test_view = document.getElementById("test-view");

const test_id = document.getElementById("test-id");

const test_note = document.getElementById("test-note");

const test_example_button = document.getElementById("test-example-button");

const kill_button = document.getElementById("kill-button");

const test_threads = document.getElementById("test-threads");

const hil_list = document.getElementById("hil-list");


//*****TIMINGS*****
//how often a running test looks for something new from the system
const LOOK_MS = 3000;

//the system waits 30s for more texts then writes, a reply this late isnt coming
const NO_REPLY_MS = 300000;


//*****HIL BRANCHES*****
//booking, escalation and contact owner call for a human every time they reply, a new branch that does needs a spot here
const HIL_BRANCHES = ["b", "e", "c_o"];


//*****STATE*****
//every test started on this page, its spot in here rides on its tab
const tests = [];

//every hil that popped up, its spot in here rides on its card
const hils = [];

//the test on screen, null means the menu is
let shown_test = null;


//*****RUN*****
//starts every script in the tray, each one is its own customer with its own id, so they all run side by side
export function run_tests(event){
    event.preventDefault();


    //*****CHECKS*****
    const webhook_url = localStorage.getItem(settings.WEBHOOK_URL_KEY);

    if(webhook_url === null || webhook_url === ""){
        menu_note.textContent = "no webhook url in settings";

        return;
    }

    if(scripts.picked_scripts.length === 0){
        menu_note.textContent = "upload a md first";

        return;
    }


    //*****CUSTOMER*****
    const customer_settings = [];

    const checkboxes = test_menu.querySelectorAll("input[type=checkbox]");

    for(let i = 0; i < checkboxes.length; i++){
        if(checkboxes[i].checked){
            customer_settings.push(checkboxes[i].value);
        }
    }

    let customer_text = "regular customer";

    if(customer_settings.length > 0){
        customer_text = "customer is " + customer_settings.join(", ");
    }


    //*****START*****
    const first_index = tests.length;

    for(let i = 0; i < scripts.picked_scripts.length; i++){
        const script = scripts.picked_scripts[i];

        //name on top, how far it is under it
        const tab = messaging.make_element("button", "tab", "");

        tab.type = "button";

        tab.setAttribute("role", "tab");

        tab.dataset.index = String(tests.length);

        const progress = messaging.make_element("span", "test-progress", "");

        tab.appendChild(messaging.make_element("span", "test-name", script.name));

        tab.appendChild(progress);

        test_tabs.appendChild(tab);

        const thread = messaging.make_element("div", "thread", "");

        test_threads.appendChild(thread);

        //same shape as the chat on the messaging tab, only the id and the thread are its own
        const chat = {"id": "test_" + crypto.randomUUID().replaceAll("-", ""), "thread": thread, "note": test_note, "example_button": test_example_button, "system_responses": []};

        const test = {"name": script.name, "messages": script.messages, "settings": customer_settings, "chat": chat, "tab": tab, "progress": progress, "status": "running", "sent": 0, "conversation": [], "hils": [], "responses_logged": 0, "pending": false};

        tests.push(test);

        add_mark(test, customer_text);

        //no await, so the next one starts right away
        run_test(test);
    }

    scripts.picked_scripts.length = 0;

    scripts.draw_script_tray();

    menu_note.textContent = "";

    show_test(tests[first_index]);
}

//plays one script from the first message to the last by itself, the status checks are where the kill switch stops it
async function run_test(test){
    const webhook_url = localStorage.getItem(settings.WEBHOOK_URL_KEY);

    for(let i = 0; i < test.messages.length; i++){
        //*****WRITE*****
        //the first message goes out exactly as is, the model fits every other one to what the system just said
        let text = test.messages[0];

        if(i > 0){
            show_progress(test, "writing");

            const script_packet = {"id": test.chat.id, "conversation": test.conversation, "script": test.messages, "next_message": test.messages[i], "settings": test.settings};

            try{
                const response = await fetch("/api/test_message", {"method": "POST", "headers": {"Content-Type": "application/json"}, "body": JSON.stringify(script_packet)});

                if(response.ok){
                    const written = await response.json();

                    text = written.text;
                }
                else{
                    end_test(test, "failed", "customer model failed " + response.status + ", " + await response.text());
                }
            }
            catch(error){
                console.error(error);

                end_test(test, "failed", "customer model failed, site unreachable");
            }
        }

        //killed while the customer was writing, or nothing got written
        if(test.status !== "running"){
            return;
        }


        //*****SEND*****
        const status = messaging.add_user_entry(test.chat, text, []);

        messaging.show_status(status, "sending", false);

        test.conversation.push({"from": "CUSTOMER", "text": text});

        test.sent++;

        show_progress(test, "waiting on reply");

        try{
            const packet = {"id": test.chat.id, "text": text, "attachments": []};

            const response = await fetch(webhook_url, {"method": "POST", "headers": {"Content-Type": "application/json"}, "body": JSON.stringify(packet)});

            if(response.ok){
                messaging.show_status(status, "sent " + response.status, false);
            }
            else{
                messaging.show_status(status, "failed " + response.status, true);

                end_test(test, "failed", "webhook failed " + response.status);
            }
        }
        catch(error){
            //a bad url, the system being down and no cors all look the same from here, the console has the rest
            console.error(error);

            messaging.show_status(status, "failed, webhook unreachable or no cors", true);

            end_test(test, "failed", "webhook unreachable or no cors");
        }


        //*****WAIT*****
        const replies_before = test.chat.system_responses.length;

        const sent_at = Date.now();

        let answered = false;

        let settled = false;

        //over once its answered, and then a whole look goes by with nothing new and nothing still being worked on
        while(!settled && test.status === "running" && Date.now() - sent_at < NO_REPLY_MS){
            await sleep(LOOK_MS);

            const got_answer = await take_update(test);

            if(got_answer){
                answered = true;
            }
            else if(answered && !test.pending){
                settled = true;
            }
        }

        if(test.status !== "running"){
            return;
        }

        //a real customer would just text again, so the script keeps going either way
        if(test.chat.system_responses.length === replies_before){
            if(answered){
                messaging.show_status(status, "no reply, the system stayed silent", true);
            }
            else{
                messaging.show_status(status, "no reply after 5 min, check the system logs", true);
            }
        }
    }

    end_test(test, "done", "done, all " + test.messages.length + " sent");
}

//takes in whatever the system did since the last look, true means it dealt with the last message
async function take_update(test){
    let update = null;

    try{
        const response = await fetch("/api/test_update?id=" + test.chat.id, {"method": "POST"});

        if(response.ok){
            update = await response.json();
        }
        else{
            console.error("TEST UPDATE: failed " + response.status);
        }
    }
    catch(error){
        console.error(error);
    }

    //one bad look is fine, theres another one in 3s, and a killed test shows nothing more
    if(update === null || test.status !== "running"){
        return false;
    }


    //*****HILS*****
    //these stay on till someone deals with them, so only a new one gets added
    for(let i = 0; i < update.hils.length; i++){
        if(!test.hils.includes(update.hils[i])){
            add_hil(test, update.hils[i]);
        }
    }

    test.hils = update.hils;


    //*****REPLIES*****
    let got_answer = false;

    for(let i = 0; i < update.packets.length; i++){
        const packet = update.packets[i];

        messaging.show_packet(test.chat, packet);

        if(packet.info !== undefined){
            if(HIL_BRANCHES.includes(packet.info.branch)){
                add_hil(test, "user_restricted, needs answer");
            }
        }
        else if(packet.message !== ""){
            test.conversation.push({"from": "BUSINESS", "text": packet.message});

            got_answer = true;
        }
    }

    //the system logs an empty response when it stays silent, so one more in its log is an answer too
    if(update.responses_logged > test.responses_logged){
        got_answer = true;
    }

    test.responses_logged = update.responses_logged;

    test.pending = update.pending;

    return got_answer;
}

//puts a hil on the left and marks the spot in the chat, so a click can jump right to it
function add_hil(test, reason){
    const mark = add_mark(test, "hil, " + reason);

    mark.classList.add("is-hil");

    const card = messaging.make_element("button", "hil", "");

    card.type = "button";

    card.dataset.index = String(hils.length);

    card.appendChild(messaging.make_element("span", "hil-test", test.name));

    card.appendChild(messaging.make_element("span", "", reason));

    card.appendChild(messaging.make_element("span", "hil-spot", "on message " + test.sent));

    //newest on top
    hil_list.prepend(card);

    hils.push({"test": test, "mark": mark});
}

//waits this many ms, same as sleep in c
async function sleep(ms){
    const timer = Promise.withResolvers();

    setTimeout(timer.resolve, ms);

    await timer.promise;
}


//*****ENDING*****
//ends a test right where it is, the chat stays so its responses can still be picked
function end_test(test, status, reason){
    //already over, a late failure cant change how it ended
    if(test.status !== "running"){
        return;
    }

    test.status = status;

    show_progress(test, status);

    add_mark(test, reason);

    if(test === shown_test){
        kill_button.hidden = true;
    }
}

//the shut off switch, kills the test on screen and leaves the others running
export function kill_test(){
    end_test(shown_test, "killed", "killed, " + shown_test.sent + " of " + shown_test.messages.length + " sent");
}


//*****SCREEN*****
//one line across the chat for anything that isnt a text, hands it back so a hil can jump to it
function add_mark(test, text){
    const mark = messaging.make_element("p", "test-mark", text);

    test.chat.thread.appendChild(mark);

    test.chat.thread.scrollTop = test.chat.thread.scrollHeight;

    return mark;
}

//the line under the name on a tab, like 3/8 waiting on reply
function show_progress(test, text){
    test.progress.textContent = test.sent + "/" + test.messages.length + " " + text;
}

//puts one test on screen, null puts the menu back
function show_test(test){
    examples.stop_picking();

    shown_test = test;

    test_menu.hidden = test !== null;

    test_view.hidden = test === null;

    menu_tab.classList.toggle("is-active", test === null);

    menu_tab.setAttribute("aria-selected", String(test === null));

    for(let i = 0; i < tests.length; i++){
        const is_shown = tests[i] === test;

        tests[i].chat.thread.hidden = !is_shown;

        tests[i].tab.classList.toggle("is-active", is_shown);

        tests[i].tab.setAttribute("aria-selected", String(is_shown));
    }

    if(test === null){
        return;
    }

    test_id.textContent = test.chat.id;

    test_note.textContent = "";

    kill_button.hidden = test.status !== "running";

    //with a lot of tests its tab can be off to the side
    test.tab.scrollIntoView({"block": "nearest", "inline": "nearest"});

    //a hidden thread cant scroll, so it catches up to the newest text here
    test.chat.thread.scrollTop = test.chat.thread.scrollHeight;
}

//a click on a test tab, or on the menu one
export function pick_test(event){
    const clicked_tab = event.target.closest(".tab");

    //clicked the gap next to the tabs
    if(clicked_tab === null){
        return;
    }

    if(clicked_tab === menu_tab){
        show_test(null);
    }
    else{
        show_test(tests[Number(clicked_tab.dataset.index)]);
    }
}

//a click on a hil, opens its test right where it popped up
export function show_hil(event){
    const card = event.target.closest(".hil");

    //clicked the gap under the hils
    if(card === null){
        return;
    }

    const hil = hils[Number(card.dataset.index)];

    show_test(hil.test);

    hil.mark.scrollIntoView({"block": "center"});
}

//the create example icon, picks from the test on screen
export function pick_from_test(){
    examples.toggle_picking(shown_test.chat);
}
