#!/usr/bin/env bash
# Cài PostgreSQL trên Ubuntu và tạo người dùng "lab" (mật khẩu "lab") + database "openbao_lab" cho bài học.
# Cần sudo. Chạy lại nhiều lần không sao.
set -euo pipefail
sudo apt-get update
sudo apt-get install -y postgresql
sudo systemctl enable --now postgresql 2>/dev/null || sudo service postgresql start
sudo -u postgres psql -tAc "SELECT 1 FROM pg_roles WHERE rolname='lab'" | grep -q 1 \
  || sudo -u postgres psql -c "CREATE ROLE lab LOGIN PASSWORD 'lab'"
sudo -u postgres psql -tAc "SELECT 1 FROM pg_database WHERE datname='openbao_lab'" | grep -q 1 \
  || sudo -u postgres createdb -O lab openbao_lab
echo "PostgreSQL sẵn sàng: postgresql://lab:lab@127.0.0.1:5432/openbao_lab"
