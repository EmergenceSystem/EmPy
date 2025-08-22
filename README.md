# EmPy - Emergence Python Client

A simple, lightweight Python client for querying the Emergence service.

## Overview

EmPy is a minimal Python port of the Erlang `em_client` module. It provides a straightforward command-line interface to query Emergence servers and display results.

## Features

- **Lightweight**: Single file, minimal dependencies
- **Configuration compatible**: Reads the same config files as the Erlang client
- **Simple usage**: One command to get results
- **Detailed logging**: Debug information for troubleshooting

## Requirements

- Python 3.6+
- `requests` library

```bash
pip install requests
```

## Configuration

EmPy reads configuration in the same order as the Erlang client:

1. **Environment variable**: `server_url`
2. **Config file**: `emergence.conf` 
   - Linux/Mac: `~/.config/emergence/emergence.conf`
   - Windows: `%APPDATA%\emergence\emergence.conf`
3. **Default**: `http://localhost:8080`

### Config file format:
```ini
[em_disco]
server_url=http://your-server:8080
```

## Usage

```bash
# Basic query
python EmPy.py "search term"

```

## Output

The client displays results in a clean format:
- URL of each result
- Indented resume/description
- Debug logs for troubleshooting

