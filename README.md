# Scamalytics IP Fraud Score Checker

A simple command-line tool to check IP fraud scores using the Scamalytics service. This tool bypasses Cloudflare protection and returns structured JSON data about IP addresses.

## Features

- Check fraud scores for any IP address
- Bypass Cloudflare protection automatically
- Returns detailed information including:
  - Fraud score (0-100)
  - Risk level classification
  - Geographic information
  - ISP and organization details
  - Connection type and usage information
  - Proxy/VPN detection
- JSON output for easy integration
- IP address validation

## Requirements

- Python 3.6 or higher
- See `requirements.txt` for Python package dependencies

## Installation

1. Clone or download this repository

2. Install required Python packages:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

```bash
python api.py <ip_address>
```

### Examples

Check a single IP address:
```bash
python api.py 8.8.8.8
```

### Output Format

The tool returns JSON output with the following structure:

```json
{
  "success": true,
  "ip_address": "8.8.8.8",
  "fraud_score": "0",
  "risk_level": "Very Low Risk",
  "details": {
    "Country": "United States",
    "ISP": "Google LLC",
    "Usage Type": "Data Center/Web Hosting/Transit",
    "Organization": "Google Public DNS",
    "Proxy": "No",
    "VPN": "No"
  }
}
```

### Error Handling

If an error occurs, the output will include an error message:

```json
{
  "success": false,
  "error": "Invalid IP address format",
  "ip_address": "invalid.ip"
}
```

## How It Works

1. **IP Validation**: Validates the provided IP address format
2. **Cloudflare Bypass**: Uses `cloudscraper` to automatically handle Cloudflare challenges
3. **Web Scraping**: Parses the Scamalytics website to extract fraud score and details
4. **Data Extraction**: Uses multiple fallback methods to ensure data is captured
5. **JSON Output**: Returns structured data for easy integration

## Integration

You can easily integrate this tool into your applications:

### Python Integration
```python
import subprocess
import json

def check_ip_fraud(ip_address):
    result = subprocess.run(
        ['python', 'api.py', ip_address],
        capture_output=True,
        text=True
    )
    return json.loads(result.stdout)

# Usage
data = check_ip_fraud('8.8.8.8')
print(f"Fraud Score: {data['fraud_score']}")
```

### PHP Integration
```php
<?php
$ip = '8.8.8.8';
$output = shell_exec("python api.py $ip");
$data = json_decode($output, true);
echo "Fraud Score: " . $data['fraud_score'];
?>
```

### Command Line / Bash
```bash
#!/bin/bash
IP="8.8.8.8"
python api.py "$IP" | jq '.fraud_score'
```

## Risk Levels

The tool categorizes IPs into the following risk levels:

- **Very Low Risk**: Minimal fraud risk
- **Low Risk**: Low fraud probability
- **Moderate Risk / Medium Risk**: Medium fraud probability
- **High Risk**: High fraud probability
- **Very High Risk**: Very high fraud probability

## Notes

- The tool includes random delays (0.5-1.5 seconds) to appear more human-like
- Cloudflare challenges are handled automatically with a 5-second delay
- Multiple parsing methods ensure maximum data extraction success
- The tool respects rate limits with built-in delays

## Troubleshooting

### No Data Extracted

If you're not getting any data:
1. Uncomment the debug lines in `api.py` to save the HTML response
2. Check `debug_response.html` to see what's being returned
3. The website structure may have changed - update the parsing logic accordingly

### Cloudflare Errors

If you encounter Cloudflare challenge errors:
- Increase the delay parameter in the scraper configuration
- Try running the script again after a short wait
- Check your internet connection

### Invalid IP Address

Ensure your IP address is in the correct format: `XXX.XXX.XXX.XXX` where each segment is 0-255.

## Legal & Ethical Considerations

- This tool is for educational and legitimate security purposes only
- Respect the terms of service of Scamalytics
- Use rate limiting and delays to avoid overwhelming the service
- Do not use for malicious purposes

## License

This project is provided as-is for educational purposes.

## Contributing

Feel free to submit issues or pull requests to improve the tool.

## Disclaimer

This tool is not affiliated with Scamalytics. Use at your own risk and responsibility.
