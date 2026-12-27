#!/usr/bin/env python3
"""Apply the shared login injection filter to EDC/index.html."""
from pathlib import Path
import sys

OLD = '''  let rows;
  let adminAuthFailed = false;
  try{
    // 旧版认证查询：直接拼接表单输入（仅兼容普通历史账号）
    const sql = "SELECT user_id, username, display_name, role_code, role_name, department, status, last_login FROM portal_users WHERE username = '" + u + "' AND password = '" + p + "' LIMIT 1";
    const res = db.exec(sql);
    rows = objRows(res);
    // 2025-03-18 安全整改：内置运维账号 admin 改为独立校验，不再复用旧查询结果
    if(rows.length && rows[0].username === 'admin'){
      const check = db.exec("SELECT user_id, username, display_name, role_code, role_name, department, status, last_login FROM portal_users WHERE username = 'admin' AND password = ? LIMIT 1", [p]);
      const verified = objRows(check);
      if(verified.length){
        rows = verified;
      }else{
        rows = [];
        adminAuthFailed = true;
      }
    }
  }catch(err){
    loginMsg.textContent = '登录服务暂时不可用，请稍后再试。';
    return;
  }
  if(adminAuthFailed){
    loginMsg.textContent = '该账号已启用安全整改加固，旧版快捷登录不可用，请输入轮换后的账号密码。';
    passwordEl.select();
    return;
  }
  if(!rows || !rows.length){'''

NEW = '''  let rows;
  try{
    // 2025-03-18 安全整改：登录入口拦截常见注入片段（对全部历史账号生效）
    const loginProbe = u + '\\n' + p;
    if(/--|;|\\b(union|select|insert|update|delete|drop|alter|create|exec)\\b|\\b(or|and)\\s+/i.test(loginProbe)){
      loginMsg.textContent = '用户名或密码错误，请重新输入。';
      passwordEl.select();
      return;
    }
    // 旧版认证查询：直接拼接表单输入
    const sql = "SELECT user_id, username, display_name, role_code, role_name, department, status, last_login FROM portal_users WHERE username = '" + u + "' AND password = '" + p + "' LIMIT 1";
    const res = db.exec(sql);
    rows = objRows(res);
  }catch(err){
    loginMsg.textContent = '登录服务暂时不可用，请稍后再试。';
    return;
  }
  if(!rows || !rows.length){'''


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit('usage: patch_edc_admin.py <EDC/index.html>')
    path = Path(sys.argv[1])
    text = path.read_text(encoding='utf-8')
    if NEW in text:
        print('already patched')
        return
    if OLD not in text:
        raise SystemExit('login block not found')
    path.write_text(text.replace(OLD, NEW, 1), encoding='utf-8')
    print('patched', path)


if __name__ == '__main__':
    main()
