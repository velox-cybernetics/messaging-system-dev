//*****IMPORTS*****
import * as messaging from "./messaging.js";


//*****PAGE PARTS*****
const script_input = document.getElementById("script-input");

const script_tray = document.getElementById("script-tray");

const menu_note = document.getElementById("menu-note");


//*****STATE*****
//scripts picked in the test menu, they wait in the tray till run gets clicked
export const picked_scripts = [];

//in "## message 1" the message 1 is only a label, so it comes off and whatever is left is the message
const MESSAGE_LABEL = /^message\s*\d+\s*[:.,-]?\s*/i;


//*****READING*****
//reads one md, # is the test name, every ## is a message, and lines under a ## are part of it, problem says why a file cant run
function read_script(file_name, file_text){
    const script = {"name": "", "messages": [], "problem": ""};

    const lines = file_text.split("\n");


    //*****LINES*****
    for(let i = 0; i < lines.length; i++){
        const line = lines[i].trimEnd();

        if(line.startsWith("# ")){
            if(script.name !== ""){
                script.problem = file_name + " has more than one # test name, its one test per md";
            }

            script.name = line.slice(2).trim();
        }
        else if(line.startsWith("##") && !line.startsWith("###")){
            script.messages.push(line.slice(2).trim().replace(MESSAGE_LABEL, ""));
        }
        else if(script.messages.length > 0){
            script.messages[script.messages.length - 1] += "\n" + line;
        }
    }


    //*****CHECKS*****
    for(let i = 0; i < script.messages.length; i++){
        script.messages[i] = script.messages[i].trim();

        if(script.messages[i] === ""){
            script.problem = file_name + " has nothing in message " + (i + 1);
        }
    }

    if(script.messages.length === 0){
        script.problem = file_name + " has no ## messages";
    }

    if(script.name === ""){
        script.problem = file_name + " has no # test name";
    }

    return script;
}


//*****TRAY*****
//opens the file picker, the real input stays hidden
export function open_script_picker(){
    script_input.click();
}

//moves the picked mds into the tray, one that cant run stays out and the note says why
export async function add_scripts(){
    menu_note.textContent = "";

    for(let i = 0; i < script_input.files.length; i++){
        const file = script_input.files[i];

        const script = read_script(file.name, await file.text());

        if(script.problem === ""){
            picked_scripts.push(script);
        }
        else{
            menu_note.textContent = script.problem;
        }
    }

    //cleared so the same md can be picked again
    script_input.value = "";

    draw_script_tray();
}

//takes one script back out, its spot in the list rides on the x button
export function remove_script(event){
    const index = event.target.dataset.index;

    //clicked the tray but not an x
    if(index === undefined){
        return;
    }

    picked_scripts.splice(Number(index), 1);

    draw_script_tray();
}

//redraws the tray, one chip per script with how many messages it has
export function draw_script_tray(){
    script_tray.textContent = "";

    for(let i = 0; i < picked_scripts.length; i++){
        messaging.add_chip(script_tray, picked_scripts[i].name + ", " + picked_scripts[i].messages.length + " messages", i);
    }
}
