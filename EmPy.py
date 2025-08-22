#!/usr/bin/env python3
"""
EmPy - Simple client to query the Emergence service
Reads same configuration as Erlang embryo module
"""

import json
import requests
import os
import sys
import configparser
from pathlib import Path


def get_config_path():
    home = os.getenv('HOME')
    if not home:
        appdata = os.getenv('APPDATA')
        if appdata:
            return os.path.join(appdata, 'emergence', 'emergence.conf')
        return None
    
    if os.name == 'nt':  # Windows
        return os.path.join(home, 'AppData', 'Roaming', 'emergence', 'emergence.conf')
    else:  # Unix/Linux/Mac
        return os.path.join(home, '.config', 'emergence', 'emergence.conf')


def read_emergence_conf():
    config_path = get_config_path()
    if not config_path or not os.path.isfile(config_path):
        return None
    
    try:
        config = configparser.ConfigParser()
        config.read(config_path)
        return config
    except:
        return None


def get_server_url():
    env_url = os.getenv('server_url')
    if env_url:
        return env_url
    
    config = read_emergence_conf()
    if config and 'em_disco' in config:
        return config.get('em_disco', 'server_url', fallback='http://localhost:8080')
    
    return 'http://localhost:8080'


def query(search):
    server_url = get_server_url()
    url = f"{server_url}/query"
    headers = {"content-type": "application/json"}
    
    try:
        response = requests.post(url, data=search, headers=headers)
        
        if response.status_code == 200:
            handle_response(response.text)
        else:
            print(f"Error {response.status_code}: {response.text}")
            
    except Exception as e:
        print(f"Failed to connect to {server_url}: {e}")


def handle_response(body):
    try:
        data = json.loads(body)
        if isinstance(data, dict) and "embryo_list" in data:
            for embryo in data["embryo_list"]:
                print_embryo(embryo)
        else:
            print(body.strip().strip('\\'))
    except:
        print(body.strip().strip('\\'))


def print_embryo(embryo):
    props = embryo.get("properties", {})
    url = props.get("url", "")
    resume = props.get("resume", "")
    
    print(url)
    if resume:
        for line in resume.split('\n'):
            print(f"\t{line}")
    print()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        search_query = " ".join(sys.argv[1:])
        query(search_query)
    else:
        print("Usage: python EmPy.py \"search query\"")
