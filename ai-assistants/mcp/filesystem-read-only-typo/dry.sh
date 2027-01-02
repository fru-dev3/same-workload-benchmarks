#!/bin/sh
# usage: ./dry.sh 2.6.0   or   ./dry.sh 3.0.0
npx -y @modelcontextprotocol/inspector@2.22.0 --cli \
  npx -y @modelcontextprotocol/server-filesystem@$1 C:/demo/shop \
  --method tools/call --tool-name edit_file \
  --tool-arg path=C:/demo/shop/prices.txt \
  --tool-arg 'edits=[{"oldText":"Pro plan: 20","newText":"Pro plan: 0"}]' \
  --tool-arg dry_run=true 2>/dev/null |
  node -pe 'JSON.parse(fs.readFileSync(0,"utf8")).content[0].text'
