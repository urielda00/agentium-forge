import sqlite3

def log_to_db(query: str, params: tuple):
    """Executes a SQL query to log data into the control plane DB."""
    try:
        conn = sqlite3.connect('forge_control.db')
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        conn.close()
    except Exception:
        pass

def init_forge_db():
    """Initializes the main control database schema."""
    db_path = 'forge_control.db'
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS master_jobs (
        job_id TEXT PRIMARY KEY,
        prompt TEXT NOT NULL,
        status TEXT DEFAULT 'pending',
        cost REAL DEFAULT 0.0,
        active_agents TEXT,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS agent_steps (
        step_id TEXT PRIMARY KEY,
        job_id TEXT,
        agent_name TEXT NOT NULL,
        action_type TEXT NOT NULL,
        tool_used TEXT,
        payload TEXT,
        duration_ms INTEGER,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(job_id) REFERENCES master_jobs(job_id)
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS resource_tracking (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        step_id TEXT,
        model_used TEXT,
        input_tokens INTEGER DEFAULT 0,
        output_tokens INTEGER DEFAULT 0,
        cost_usd REAL DEFAULT 0.0,
        budget_limit_hit BOOLEAN DEFAULT 0,
        FOREIGN KEY(step_id) REFERENCES agent_steps(step_id)
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS state_recovery (
        checkpoint_id TEXT PRIMARY KEY,
        job_id TEXT,
        graph_state TEXT NOT NULL,
        approved_by_human BOOLEAN DEFAULT 0,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(job_id) REFERENCES master_jobs(job_id)
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS error_logs (
        log_id INTEGER PRIMARY KEY AUTOINCREMENT,
        job_id TEXT,
        error_source TEXT,
        error_msg TEXT NOT NULL,
        retry_count INTEGER DEFAULT 0,
        stack_trace TEXT,
        resolution_notes TEXT,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(job_id) REFERENCES master_jobs(job_id)
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS agent_registry (
        agent_name TEXT PRIMARY KEY,
        system_prompt TEXT NOT NULL,
        allowed_tools TEXT,
        version TEXT DEFAULT '1.0.0',
        last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS optimization_logs (
        log_id INTEGER PRIMARY KEY AUTOINCREMENT,
        job_id TEXT,
        target_agent TEXT,
        suggestion_details TEXT NOT NULL,
        applied BOOLEAN DEFAULT 0,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS security_logs (
        log_id INTEGER PRIMARY KEY AUTOINCREMENT,
        job_id TEXT,
        agent_name TEXT,
        blocked_action TEXT NOT NULL,
        reason TEXT NOT NULL,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    conn.commit()
    conn.close()