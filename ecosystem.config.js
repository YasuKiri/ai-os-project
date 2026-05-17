module.exports = {
  apps: [
    {
      name: "ai-os",

      // =========================================================
      // ■ 起動設定
      // =========================================================
      script: "uvicorn",
      args: "main:app --host 0.0.0.0 --port 8000",
      interpreter: "none",

      instances: 1,
      exec_mode: "fork",

      // =========================================================
      // ■ 自動再起動
      // =========================================================
      autorestart: true,
      watch: false,

      min_uptime: 10000,
      restart_delay: 3000,
      exp_backoff_restart_delay: 1000,
      max_restarts: 10,
      kill_timeout: 5000,

      wait_ready: false,

      max_memory_restart: "500M",

      // =========================================================
      // ■ ENV（基本）
      // =========================================================
      env: {
        NODE_ENV: "production",
        PYTHONUNBUFFERED: "1"
      },

      // =========================================================
      // ■ ENV（本番）
      // ※ ここは「OS側export or .env + load_dotenv」で補完
      // =========================================================
      env_production: {
        NODE_ENV: "production",
        PYTHONUNBUFFERED: "1",

        OPENAI_API_KEY: process.env.OPENAI_API_KEY,
        TELEGRAM_BOT_TOKEN: process.env.TELEGRAM_BOT_TOKEN,
        TELEGRAM_CHAT_ID: process.env.TELEGRAM_CHAT_ID
      },

      // =========================================================
      // ■ ログ
      // =========================================================
      error_file: "./logs/pm2-error.log",
      out_file: "./logs/pm2-out.log",
      log_date_format: "YYYY-MM-DD HH:mm:ss",

      combine_logs: true,
      merge_logs: true
    }
  ]
};