fx_version 'cerulean'
game 'gta5'
lua54 'yes'

author 'NORTHSTAR and contributors'
description 'cinekit: films written as Lua files, played shot by shot in slow motion for a screen recorder'
version '1.0.0'

files { 'html/words.html' }

client_scripts {
    'client/pace.js',
    'client/curve.lua',
    'client/words.lua',
    'client/stage.lua',
    'client/director.lua',
}

server_script 'server.lua'
