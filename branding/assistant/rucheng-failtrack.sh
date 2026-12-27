# 如承 OS：记录上一条失败的终端命令，供「如承助手」一键修复（bash 交互式 shell）
if [ -n "${BASH_VERSION:-}" ]; then

  # 命令里常常带密码/令牌（curl -H "Authorization: Bearer …"、mysql -p…、export API_KEY=…）。
  # 这份记录会落盘到 ~/.cache/rucheng/last_fail.json，而且「让如承修」会把它发给模型分析，
  # 所以写之前先把敏感值抹掉。原则：宁可多抹 —— 抹多了只是不好看，漏了是泄露。
  __rucheng_redact() {
    sed -E \
      -e 's/((^|[^[:alnum:]_])(--)?(password|passwd|pass|secret|token|apikey|api[-_]key|auth|authorization|credential)(=|[[:space:]]+))[^[:space:]]+/\1<redacted>/Ig' \
      -e 's/([A-Za-z0-9_]*(KEY|TOKEN|SECRET|PASSWORD)[A-Za-z0-9_]*=)[^[:space:]]+/\1<redacted>/g' \
      -e 's#(https?://[^:/[:space:]]+:)[^@/[:space:]]+@#\1<redacted>@#g' \
      -e 's/(^|[[:space:]])(sk|pk|ghp|gho|ghs|xox[baprs])-[A-Za-z0-9_-]{8,}/\1<redacted>/g' \
      -e 's/((curl|wget)[^|;&]*(--user|-u)[[:space:]]+[^:[:space:]]+:)[^[:space:]]+/\1<redacted>/g' \
      -e 's/((mysql|mysqldump|mariadb|smbclient|ldapsearch)[^|;&]*[[:space:]]-p)[^[:space:]]+/\1<redacted>/g' \
      -e 's/((redis-cli|valkey-cli)[^|;&]*[[:space:]]-a)[[:space:]]*[^[:space:]]+/\1 <redacted>/g'
  }

  __rucheng_failtrack() {
    local __ec=$?
    if [ "$__ec" -ne 0 ] && [ "$__ec" -ne 130 ]; then
      local __cmd=""
      __cmd=$(HISTTIMEFORMAT= builtin history 1 2>/dev/null | sed 's/^ *[0-9][0-9]* *//')
      case "$__cmd" in
        ""|*rucheng-assistant*|*rucheng-fix*|*__rucheng_failtrack*) ;;
        *)
          # 先脱敏、去控制字符、截断，再做 JSON 转义
          __cmd=$(printf '%s' "$__cmd" | __rucheng_redact | tr '\n\t' '  ' | cut -c1-400)
          __cmd=${__cmd//\\/\\\\}
          __cmd=${__cmd//\"/\\\"}
          mkdir -p "$HOME/.cache/rucheng" 2>/dev/null
          printf '{"cmd":"%s","code":%d,"time":%s}\n' "$__cmd" "$__ec" "$(date +%s)" \
            > "$HOME/.cache/rucheng/last_fail.json" 2>/dev/null
          chmod 600 "$HOME/.cache/rucheng/last_fail.json" 2>/dev/null
          ;;
      esac
    fi
    return 0
  }
  PROMPT_COMMAND="__rucheng_failtrack${PROMPT_COMMAND:+;$PROMPT_COMMAND}"
  fix() { (rucheng-assistant --fix-last >/dev/null 2>&1 &) ; }
fi
