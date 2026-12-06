# Setting Up PostgreSQL

## What is PostgreSQL?

PostgreSQL (often called "Postgres") is a powerful, open-source relational database management system. It's used by companies like Apple, Netflix, Spotify, and Instagram.

### Why PostgreSQL?

- **Free and Open Source** - No licensing fees
- **Standards Compliant** - Follows SQL standards closely
- **Feature Rich** - Supports advanced features like JSON, full-text search, and GIS
- **Reliable** - Over 30 years of development
- **Widely Used** - Skills transfer to any job

---

## Installation Guide

### Windows

1. **Download the Installer**
   - Go to [postgresql.org/download/windows](https://www.postgresql.org/download/windows/)
   - Click "Download the installer"
   - Select the latest version (**PostgreSQL 19**, released November 2026). Version 18 also works for everything in this book.

2. **Run the Installer**
   - Double-click the downloaded `.exe` file
   - Click "Next" through the welcome screens

3. **Choose Installation Directory**
   - Default is usually fine: `C:\Program Files\PostgreSQL\19`
   - Click "Next"

4. **Select Components**
   - Keep all components selected:
     - ✅ PostgreSQL Server
     - ✅ pgAdmin 4 (optional; we use DBeaver, but it does no harm)
     - ✅ Stack Builder (optional)
     - ✅ Command Line Tools (**required**: this gives you `psql` and `pg_dump`)
   - Click "Next"

5. **Choose Data Directory**
   - Default is fine
   - Click "Next"

6. **Set Password**
   - **IMPORTANT:** Choose a password you'll remember!
   - This is the password for the `postgres` superuser
   - Write it down somewhere safe
   - Click "Next"

7. **Choose Port**
   - Default port: `5432`
   - Keep the default unless you have a conflict
   - Click "Next"

8. **Complete Installation**
   - Click "Next" through remaining screens
   - Click "Finish"

```{warning}
Remember your password! You'll need it to connect to PostgreSQL.
```
<br>
<br>
### macOS

#### Option 1: Postgres.app (Recommended)

1. **Download Postgres.app**
   - Go to [postgresapp.com](https://postgresapp.com/)
   - Click "Download"
   - Move to your Applications folder

2. **Launch Postgres.app**
   - Open from Applications
   - Click "Initialize" to create a new server
   - Click "Start" to run the server

3. **Configure Command Line (Optional)**
   ```bash
   sudo mkdir -p /etc/paths.d && echo /Applications/Postgres.app/Contents/Versions/latest/bin | sudo tee /etc/paths.d/postgresapp
   ```

#### Option 2: Homebrew

```bash
# Install Homebrew first if needed: https://brew.sh
brew search postgresql          # find the newest version number
brew install postgresql@19
brew services start postgresql@19
```
<br>
<br>
### Linux (Ubuntu/Debian)

```bash
# Update package list
sudo apt update

# Install PostgreSQL
sudo apt install postgresql postgresql-contrib

# Start the service
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Set a password for the postgres user
sudo -u postgres psql
ALTER USER postgres PASSWORD 'your_password';
\q
```

---

## Verifying Your Installation

### Windows
1. Open "SQL Shell (psql)" from the Start menu
2. Press Enter to accept defaults for Server, Database, Port, Username
3. Enter your password when prompted
4. You should see the `postgres=#` prompt

### macOS/Linux
1. Open Terminal
2. Type: `psql -U postgres`
3. Enter your password
4. You should see the `postgres=#` prompt

### Test Commands

Once connected, try these commands:

```sql
-- Show PostgreSQL version
SELECT version();

-- List all databases
\l

-- Quit
\q
```

---

## Creating Your First Database

Let's create a database for this course:

First, connect from your terminal (or open **SQL Shell (psql)** on Windows):

```bash
psql -U postgres
```

Then, at the `postgres=#` prompt:

```sql
-- Create the database we use throughout the book
CREATE DATABASE library_db;

-- List databases to confirm
\l

-- Connect to the new database
\c library_db
-- You should see: You are now connected to database "library_db"
```

```{note}
Lines starting with `\` (like `\l` and `\c`) are **psql meta-commands**, not SQL. They work in psql but not in DBeaver. In DBeaver you create and switch databases with the mouse, which the next chapter shows.
```

You will load the course's running example, the Prairie Lakes Public Library database, into `library_db` in [The Course Database](course-database.md).

---

## Common Connection Settings

When connecting to PostgreSQL, you'll typically need:

| Setting | Default Value |
|---------|--------------|
| Host | `localhost` |
| Port | `5432` |
| Database | `postgres` (default) or your database name |
| Username | `postgres` |
| Password | What you set during installation |

---

## Troubleshooting

### "Connection refused" error
- Make sure PostgreSQL service is running
- Windows: Check the Services app for "postgresql-x64-19"
- macOS: Make sure Postgres.app is running
- Linux: `sudo systemctl status postgresql`

### "Password authentication failed"
- Double-check your password
- Make sure you're using the correct username (`postgres`)

### "Port already in use"
- Another application is using port 5432
- Either stop that application or use a different port

### Need to Reset Password?

**Windows:**
1. Edit `pg_hba.conf` (in PostgreSQL data directory)
2. Change `scram-sha-256` to `trust` temporarily (only on the lines for `127.0.0.1` and `::1`)
3. Restart the PostgreSQL service
4. Connect and set a new password: `ALTER USER postgres PASSWORD 'newpassword';`
5. Change `pg_hba.conf` back to `scram-sha-256`
6. Restart PostgreSQL

```{warning}
Never leave `trust` in place. It lets anyone on your computer connect as the superuser without a password.
```

### A note on `md5` passwords

Older tutorials tell you to use `md5` in `pg_hba.conf`. Don't. PostgreSQL's modern password method is **`scram-sha-256`**, which has been the default since version 14. In PostgreSQL 19, logging in with an `md5` password now produces a warning, because `md5` is deprecated and will be removed in a future release. If you see that warning, reset your password (step 4 above) and make sure `pg_hba.conf` says `scram-sha-256`. We come back to *why* this matters in [Module 14](../module14/security-privacy.md).

---

## Summary

You've installed PostgreSQL and can:
- ✅ Start the PostgreSQL server
- ✅ Connect using psql
- ✅ Create a new database

---

**Next:** [Setting Up DBeaver](setup-dbeaver.md)

```{admonition} AI check
:class: tip
**What AI tools do here.** AI assistants write installation steps in seconds, often for a different operating system, an older PostgreSQL version, or a setup that isn't yours.

**What you need to know to check them.** What each step in this chapter does: the version you installed, where `psql` lives, port 5432, and what the `postgres` password protects.

**Try it.** Ask an AI how to install PostgreSQL on your computer. Compare its steps with this chapter, and note one step it got wrong, skipped, or added. (Not for graded work; see the course's AI Use Policy.)
```

