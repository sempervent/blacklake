#!/usr/bin/env bash
set -euo pipefail

# pgBackRest backup script with Blacklake registration
# This script creates backups and registers them in Blacklake

echo "Starting pgBackRest backup process..."

# Create backup
echo "Creating pgBackRest backup..."
pgbackrest --stanza=blacklake --type=full backup

# Generate backup manifest
ts=$(date -u +%Y%m%dT%H%M%SZ)
backup_dir="backups/blacklake"
manifest_file="${backup_dir}/full-${ts}.json"

# Create backup directory
mkdir -p "$backup_dir"

# Generate backup info as JSON
echo "Generating backup manifest..."
pgbackrest --stanza=blacklake info --output=json > "$manifest_file"

# Calculate file size and checksum
file_size=$(wc -c < "$manifest_file")
file_checksum=$(sha256sum "$manifest_file" | awk '{print $1}')

# Create JSON-LD sidecar for backup object
blmeta=".bl/objects/backup-${ts}.jsonld"
mkdir -p .bl/objects

cat > "$blmeta" <<EOF
{
  "@context": "../contexts/blacklake.context.jsonld",
  "id": "bl:backup:${ts}",
  "type": ["Object", "dcterms:Dataset"],
  "title": "Postgres full backup ${ts}",
  "description": "pgBackRest full backup with WAL, stanza blacklake",
  "mime": "application/json",
  "size": ${file_size},
  "checksum": "${file_checksum}",
  "algo": "sha256",
  "created": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  "keyword": ["backup", "postgres", "pgbackrest", "blacklake"],
  "dcterms:creator": {
    "type": "foaf:Person",
    "foaf:name": "pgBackRest Backup System"
  },
  "dcterms:rights": "Backup data - restricted access",
  "dcterms:license": "https://opensource.org/licenses/MIT"
}
EOF

# Register backup in Blacklake
echo "Registering backup in Blacklake..."
if command -v blacklake &> /dev/null; then
    blacklake meta add "$manifest_file" \
        --title "Postgres full backup ${ts}" \
        --description "pgBackRest full backup with WAL, stanza blacklake" \
        --creator "pgBackRest Backup System" \
        --keywords "backup,postgres,pgbackrest,blacklake"

    blacklake add "$manifest_file"
    blacklake commit -m "backup: full ${ts}"

    # Only push if not in dry-run mode
    if [ "${DRY_RUN:-false}" != "true" ]; then
        blacklake push
    else
        echo "Dry run mode - skipping push"
    fi
else
    echo "Warning: blacklake CLI not found - backup not registered"
fi

echo "Backup completed successfully: ${manifest_file}"
echo "Metadata registered: ${blmeta}"
