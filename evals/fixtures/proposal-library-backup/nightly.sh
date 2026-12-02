#!/bin/sh
set -eu

cp "$REGISTER_DIR/register.sqlite3" "$OFFICE_DRIVE/register-nightly.sqlite3"
