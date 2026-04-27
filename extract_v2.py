import json
import os
import sys
import argparse
import urllib.request
import urllib.error

def main():
    parser = argparse.ArgumentParser(description="Download smart contracts from Etherscan V2 API.")
    parser.add_argument("address", help="The smart contract address to download")
    parser.add_argument("--apikey", help="Etherscan API key", default=os.environ.get("ETHERSCAN_API_KEY", ""))
    parser.add_argument("--chainid", help="Chain ID (default: 1 for Ethereum Mainnet)", default="1")
    parser.add_argument("--outdir", help="Output directory", default=os.getcwd())

    args = parser.parse_args()

    if not args.apikey:
        print("Error: API key is required. Pass it via --apikey or set ETHERSCAN_API_KEY environment variable.")
        sys.exit(1)

    url = f"https://api.etherscan.io/v2/api?chainid={args.chainid}&module=contract&action=getsourcecode&address={args.address}&apikey={args.apikey}"

    print(f"Fetching source code for {args.address} on chain {args.chainid}...")
    try:
        with urllib.request.urlopen(url) as response:
            data = json.loads(response.read().decode())
    except Exception as e:
        print("Error fetching data:", e)
        sys.exit(1)

    if data.get('status') != '1':
        print("API Error:", data.get('message'), data.get('result'))
        sys.exit(1)

    result = data.get('result', [])
    if not result:
        print("No result found.")
        sys.exit(1)

    contract = result[0]
    contract_name = contract.get('ContractName', 'UnknownContract')
    source_code = contract.get('SourceCode', '')

    out_dir = os.path.join(args.outdir, f"DownloadedContracts_{contract_name}")
    os.makedirs(out_dir, exist_ok=True)

    # SourceCode might be just a string (single file), or a JSON-like string (multi-file format).
    if source_code.startswith('{{'):
        # Standard JSON-input format, usually starts with {{ and ends with }}
        source_code = source_code[1:-1]

    try:
        source_json = json.loads(source_code)
        # Could be standard json like {"sources": {"Contract.sol": {"content": "..."}}}
        if 'sources' in source_json:
            sources = source_json['sources']
            for file_path, file_data in sources.items():
                content = file_data.get('content', '')
                full_path = os.path.join(out_dir, file_path)
                os.makedirs(os.path.dirname(full_path), exist_ok=True)
                with open(full_path, 'w') as out_f:
                    out_f.write(content)
                print(f"Written {full_path}")
        else:
            # Just a dictionary mapping path -> content
            for file_path, content in source_json.items():
                if isinstance(content, dict) and 'content' in content:
                    content = content['content']
                full_path = os.path.join(out_dir, file_path)
                os.makedirs(os.path.dirname(full_path), exist_ok=True)
                with open(full_path, 'w') as out_f:
                    out_f.write(content)
                print(f"Written {full_path}")
    except json.JSONDecodeError:
        # Single file
        file_path = os.path.join(out_dir, f"{contract_name}.sol")
        with open(file_path, 'w') as out_f:
            out_f.write(source_code)
        print(f"Written {file_path}")

    print(f"All files successfully extracted to {out_dir}")

if __name__ == "__main__":
    main()
