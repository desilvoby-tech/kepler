#!/bin/bash
# antibot для kepler.by (заявки) и crm.kepler.by (вход) — 03.12.2026, ЗАМ. Виджет Cloudflare Turnstile «kepler-zayavki».
set -u
PLUGIN_B64='PD9waHAKLyogYW50aWJvdCAoMDMuMTIuMjAyNiwg0JfQkNCcKTogQ2xvdWRmbGFyZSBUdXJuc3RpbGUg0LTQu9GPINC30LDRj9Cy0L7QuiDQuNC3INGE0L7RgNC8IGtlcGxlci5ieSAoL2twbC92MS9zZW5kKS4KICAg0J/RgNC+0LLQtdGA0Y/QtdGCINGC0L7Qu9GM0LrQviDRgdC+0L7QsdGJ0LXQvdC40Y8sINC60L7RgtC+0YDRi9C1INC90LDRh9C40L3QsNGO0YLRgdGPINGBIMKr8J+TnSDQl9Cw0Y/QstC60LAg0YEg0YHQsNC50YLQsMK7ICjQuNGFINGI0LvRkdGCIGFzc2V0cy9rZXBsZXItZm9ybXMuanMg0YEg0LfQsNCz0L7Qu9C+0LLQutC+0LwgWC1UdXJuc3RpbGUtVG9rZW4pLgogICDQntC90LvQsNC50L0t0YfQsNGCINC90LAg0YHQsNC50YLQtSDQvdC1INC30LDRgtGA0LDQs9C40LLQsNC10YLRgdGPLiDQodC10LrRgNC10YIg4oCUINGE0LDQudC7IHdwLWNvbnRlbnQva3BsLXR1cm5zdGlsZS5zZWNyZXQgKFNlY3JldCBrZXkg0LLQuNC00LbQtdGC0LAga2VwbGVyLXpheWF2a2kpLgogICDQndC10YIg0YTQsNC50LvQsCDigJQg0L/RgNC+0LLQtdGA0LrQsCDQstGL0LrQu9GO0YfQtdC90LAuINCe0YLQutC70Y7Rh9C40YLRjCDigJQg0YPQtNCw0LvQuNGC0Ywg0Y3RgtC+0YIg0YTQsNC50Lsg0LjQu9C4IGtwbC10dXJuc3RpbGUuc2VjcmV0LiAqLwphZGRfZmlsdGVyKCdyZXN0X3ByZV9kaXNwYXRjaCcsIGZ1bmN0aW9uICgkcmVzdWx0LCAkc2VydmVyLCAkcmVxdWVzdCkgewoJaWYgKCRyZXF1ZXN0LT5nZXRfcm91dGUoKSAhPT0gJy9rcGwvdjEvc2VuZCcgfHwgJHJlcXVlc3QtPmdldF9tZXRob2QoKSAhPT0gJ1BPU1QnKSByZXR1cm4gJHJlc3VsdDsKCSRmID0gV1BfQ09OVEVOVF9ESVIgLiAnL2twbC10dXJuc3RpbGUuc2VjcmV0JzsKCWlmICghaXNfcmVhZGFibGUoJGYpKSByZXR1cm4gJHJlc3VsdDsKCSRzZWNyZXQgPSB0cmltKChzdHJpbmcpIGZpbGVfZ2V0X2NvbnRlbnRzKCRmKSk7CglpZiAoJHNlY3JldCA9PT0gJycpIHJldHVybiAkcmVzdWx0OwoJJHAgPSAkcmVxdWVzdC0+Z2V0X2pzb25fcGFyYW1zKCk7CgkkdGV4dCA9IChpc19hcnJheSgkcCkgJiYgaXNzZXQoJHBbJ3RleHQnXSkpID8gKHN0cmluZykgJHBbJ3RleHQnXSA6IChzdHJpbmcpICRyZXF1ZXN0LT5nZXRfcGFyYW0oJ3RleHQnKTsKCWlmIChzdHJwb3MobHRyaW0oJHRleHQpLCAi8J+TnSDQl9Cw0Y/QstC60LAg0YEg0YHQsNC50YLQsCIpICE9PSAwKSByZXR1cm4gJHJlc3VsdDsKCSR0b2tlbiA9IChzdHJpbmcpICRyZXF1ZXN0LT5nZXRfaGVhZGVyKCd4LXR1cm5zdGlsZS10b2tlbicpOwoJaWYgKCR0b2tlbiA9PT0gJycpIHJldHVybiBuZXcgV1BfRXJyb3IoJ2NhcHRjaGEnLCAnY2FwdGNoYSByZXF1aXJlZCcsIGFycmF5KCdzdGF0dXMnID0+IDQwMykpOwoJJHIgPSB3cF9yZW1vdGVfcG9zdCgnaHR0cHM6Ly9jaGFsbGVuZ2VzLmNsb3VkZmxhcmUuY29tL3R1cm5zdGlsZS92MC9zaXRldmVyaWZ5JywgYXJyYXkoJ3RpbWVvdXQnID0+IDEwLAoJCSdib2R5JyA9PiBhcnJheSgnc2VjcmV0JyA9PiAkc2VjcmV0LCAncmVzcG9uc2UnID0+ICR0b2tlbiwgJ3JlbW90ZWlwJyA9PiBpc3NldCgkX1NFUlZFUlsnUkVNT1RFX0FERFInXSkgPyAkX1NFUlZFUlsnUkVNT1RFX0FERFInXSA6ICcnKSkpOwoJaWYgKGlzX3dwX2Vycm9yKCRyKSkgeyBlcnJvcl9sb2coJ2twbC1hbnRpYm90OiBzaXRldmVyaWZ5INC90LXQtNC+0YHRgtGD0L/QtdC9LCDQt9Cw0Y/QstC60LAg0L/RgNC+0L/Rg9GJ0LXQvdCwINCx0LXQtyDQv9GA0L7QstC10YDQutC4Jyk7IHJldHVybiAkcmVzdWx0OyB9CgkkaiA9IGpzb25fZGVjb2RlKHdwX3JlbW90ZV9yZXRyaWV2ZV9ib2R5KCRyKSwgdHJ1ZSk7CglpZiAoZW1wdHkoJGpbJ3N1Y2Nlc3MnXSkpIHJldHVybiBuZXcgV1BfRXJyb3IoJ2NhcHRjaGEnLCAnY2FwdGNoYSBmYWlsZWQnLCBhcnJheSgnc3RhdHVzJyA9PiA0MDMpKTsKCXJldHVybiAkcmVzdWx0Owp9LCA1LCAzKTsK'
PATCH_B64='IyAtKi0gY29kaW5nOiB1dGYtOCAtKi0KIyBhbnRpYm90INC00LvRjyBjcm0ua2VwbGVyLmJ5IChTZXJ2aXNLQyBzZXJ2ZXIuanMpOiBUdXJuc3RpbGUg0L3QsCDRhNC+0YDQvNC1INCy0YXQvtC00LAuCmltcG9ydCBzeXMsIHNodXRpbCwgdGltZSwgc3VicHJvY2VzcwpmID0gc3lzLmFyZ3ZbMV0KcyA9IG9wZW4oZiwgZW5jb2Rpbmc9J3V0Zi04JykucmVhZCgpCmlmICdUU19TSVRFS0VZJyBpbiBzOgogICAgcHJpbnQoJ9Cj0JbQlSDQodCi0J7QmNCiOiBzZXJ2ZXIuanMg0YPQttC1INGBINCw0L3RgtC40LHQvtGC0L7QvCcpOyBzeXMuZXhpdCgwKQpSID0gWwooImNvbnN0IExPR0lOX0hUTUwgPSBrZXkgPT4gYCIsCiAiIiIvKiBhbnRpYm90ICgwMy4xMi4yMDI2LCDQl9CQ0JwpOiBDbG91ZGZsYXJlIFR1cm5zdGlsZSDCq9C90LUg0YDQvtCx0L7RgsK7INC90LAg0LLRhdC+0LTQtS4g0JLQuNC00LbQtdGCIGtlcGxlci16YXlhdmtpICjQsNC60LrQsNGD0L3RgiBwcmltZXJha2MpLgogICDQktC60LvRjtGH0LDQtdGC0YHRjywg0LXRgdC70Lgg0LXRgdGC0Ywgc3RvcmUvdHVybnN0aWxlLnNlY3JldCAoU2VjcmV0IGtleSDQstC40LTQttC10YLQsCkuINCd0LXRgiDRhNCw0LnQu9CwIOKAlCDQstGF0L7QtCDQutCw0Log0YDQsNC90YzRiNC1LiAqLwpjb25zdCBUU19TSVRFS0VZID0gJzB4NEFBQUFBQUdlQVk4VjAyT1N5ZUdxdic7CmNvbnN0IFRTX1NFQ1JFVCA9ICgoKSA9PiB7IHRyeSB7IHJldHVybiBmcy5yZWFkRmlsZVN5bmMocGF0aC5qb2luKFNUT1JFLCAndHVybnN0aWxlLnNlY3JldCcpLCAndXRmOCcpLnRyaW0oKTsgfSBjYXRjaCAoZSkgeyByZXR1cm4gJyc7IH0gfSkoKTsKYXN5bmMgZnVuY3Rpb24gdHNPayh0b2tlbiwgaXApIHsKICBpZiAoIVRTX1NFQ1JFVCkgcmV0dXJuIHRydWU7CiAgaWYgKCF0b2tlbikgcmV0dXJuIGZhbHNlOwogIHRyeSB7CiAgICBjb25zdCByID0gYXdhaXQgZmV0Y2goJ2h0dHBzOi8vY2hhbGxlbmdlcy5jbG91ZGZsYXJlLmNvbS90dXJuc3RpbGUvdjAvc2l0ZXZlcmlmeScsIHsgbWV0aG9kOiAnUE9TVCcsIGhlYWRlcnM6IHsgJ2NvbnRlbnQtdHlwZSc6ICdhcHBsaWNhdGlvbi94LXd3dy1mb3JtLXVybGVuY29kZWQnIH0sIGJvZHk6IG5ldyBVUkxTZWFyY2hQYXJhbXMoeyBzZWNyZXQ6IFRTX1NFQ1JFVCwgcmVzcG9uc2U6IFN0cmluZyh0b2tlbiksIHJlbW90ZWlwOiBpcCB8fCAnJyB9KSB9KTsKICAgIHJldHVybiAhIShhd2FpdCByLmpzb24oKSkuc3VjY2VzczsKICB9IGNhdGNoIChlKSB7IGNvbnNvbGUubG9nKCd0dXJuc3RpbGUg0L3QtdC00L7RgdGC0YPQv9C10L0sINCy0YXQvtC0INCx0LXQtyDQv9GA0L7QstC10YDQutC4OicsIGUubWVzc2FnZSk7IHJldHVybiB0cnVlOyB9Cn0KY29uc3QgTE9HSU5fSFRNTCA9IGtleSA9PiBgIiIiKSwKKCI6IGtleSA9PT0gJ3dhaXQnID8gJzxkaXYgY2xhc3M9ZXJyPtCh0LvQuNGI0LrQvtC8INC80L3QvtCz0L4g0L/QvtC/0YvRgtC+0LouINCf0L7QtNC+0LbQtNC40YLQtSAxNSDQvNC40L3Rg9GCLjwvZGl2PicgOiAnJ30iLAogIjoga2V5ID09PSAnd2FpdCcgPyAnPGRpdiBjbGFzcz1lcnI+0KHQu9C40YjQutC+0Lwg0LzQvdC+0LPQviDQv9C+0L/Ri9GC0L7Qui4g0J/QvtC00L7QttC00LjRgtC1IDE1INC80LjQvdGD0YIuPC9kaXY+JyA6IGtleSA9PT0gJ2NhcHRjaGEnID8gJzxkaXYgY2xhc3M9ZXJyPtCd0LUg0L/RgNC+0LnQtNC10L3QsCDQv9GA0L7QstC10YDQutCwIMKr0L3QtSDRgNC+0LHQvtGCwrsuINCf0L7Qv9GA0L7QsdGD0LnRgtC1INC10YnRkSDRgNCw0LcuPC9kaXY+JyA6ICcnfSIpLAooIjxidXR0b24+0JLQvtC50YLQuDwvYnV0dG9uPjwvZm9ybT4iLAogIiR7VFNfU0VDUkVUID8gYDxkaXYgY2xhc3M9XCJjZi10dXJuc3RpbGVcIiBkYXRhLXNpdGVrZXk9XCIke1RTX1NJVEVLRVl9XCIgZGF0YS1sYW5ndWFnZT1cInJ1XCIgZGF0YS10aGVtZT1cImRhcmtcIiBzdHlsZT1cIm1hcmdpbi1ib3R0b206MTJweDttaW4taGVpZ2h0OjY1cHhcIj48L2Rpdj48c2NyaXB0IHNyYz1cImh0dHBzOi8vY2hhbGxlbmdlcy5jbG91ZGZsYXJlLmNvbS90dXJuc3RpbGUvdjAvYXBpLmpzXCIgYXN5bmMgZGVmZXI+PC9zY3JpcHQ+YCA6ICcnfTxidXR0b24+0JLQvtC50YLQuDwvYnV0dG9uPjwvZm9ybT4iKSwKKCJyZXR1cm4gcmVzLmVuZChMT0dJTl9IVE1MKCd3YWl0JykpOyB9IiwKICIiInJldHVybiByZXMuZW5kKExPR0lOX0hUTUwoJ3dhaXQnKSk7IH0KICAgIHsgbGV0IHRvazsgdHJ5IHsgdG9rID0gSlNPTi5wYXJzZShyYXcpWydjZi10dXJuc3RpbGUtcmVzcG9uc2UnXTsgfSBjYXRjaCAoZSkgeyB0b2sgPSBuZXcgVVJMU2VhcmNoUGFyYW1zKHJhdykuZ2V0KCdjZi10dXJuc3RpbGUtcmVzcG9uc2UnKTsgfQogICAgICBpZiAoIShhd2FpdCB0c09rKHRvaywgaXApKSkgeyBmLnB1c2goRGF0ZS5ub3coKSk7IGxvZ2luRmFpbHMuc2V0KGlwLCBmKTsgcmVzLndyaXRlSGVhZCgyMDAsIHsgJ2NvbnRlbnQtdHlwZSc6ICd0ZXh0L2h0bWw7IGNoYXJzZXQ9dXRmLTgnIH0pOyByZXR1cm4gcmVzLmVuZChMT0dJTl9IVE1MKCdjYXB0Y2hhJykpOyB9IH0iIiIpLApdCmZvciBhLCBiIGluIFI6CiAgICBpZiBzLmNvdW50KGEpICE9IDE6CiAgICAgICAgcHJpbnQoJyEhINCd0JUg0J3QkNCo0IHQmyDQnNCV0KHQotCeINCU0JvQryDQktCh0KLQkNCS0JrQmCAoJyArIHN0cihzLmNvdW50KGEpKSArICcpOiAnICsgYVs6NTBdKTsgc3lzLmV4aXQoMSkKICAgIHMgPSBzLnJlcGxhY2UoYSwgYikKYmsgPSBmICsgJy5iYWstYW50aWJvdC0nICsgdGltZS5zdHJmdGltZSgnJVklbSVkJUglTSVTJykKc2h1dGlsLmNvcHkyKGYsIGJrKQpvcGVuKGYgKyAnLm5ldycsICd3JywgZW5jb2Rpbmc9J3V0Zi04Jykud3JpdGUocykKaWYgc3VicHJvY2Vzcy5ydW4oWydub2RlJywgJy0tY2hlY2snLCBmICsgJy5uZXcnXSkucmV0dXJuY29kZSAhPSAwOgogICAgcHJpbnQoJyEhINCe0KjQmNCR0JrQkCDQodCY0J3QotCQ0JrQodCY0KHQkCDigJQg0L3QuNGH0LXQs9C+INC90LUg0LjQt9C80LXQvdC10L3QvicpOyBzeXMuZXhpdCgxKQpzaHV0aWwubW92ZShmICsgJy5uZXcnLCBmKQpwcmludCgnc2VydmVyLmpzINC+0LHQvdC+0LLQu9GR0L0sINC60L7Qv9C40Y86ICcgKyBiaykK'
say() { echo "== $*"; }
die() { echo "!! $*"; exit 1; }

# --- 1. где что лежит ---
WPS=$(for d in /var/www/*kepler*/wp-content /var/www/*kepler*/*/wp-content /var/www/*/wp-content; do [ -f "$d/../wp-config.php" ] && grep -qsi kepler "$d/../wp-config.php" && readlink -f "$d"; done | sort -u)
[ -z "$WPS" ] && WPS=$(for d in /var/www/*kepler*/wp-content /var/www/*kepler*/*/wp-content; do [ -f "$d/../wp-config.php" ] && readlink -f "$d"; done | sort -u)
[ "$(echo "$WPS" | grep -c .)" = 1 ] || { echo "Найдено WordPress: [$WPS]"; ls -la /var/www; die "Не нашёл WordPress kepler.by однозначно — пришлите этот вывод"; }
WP="$WPS"; say "WordPress kepler.by: $WP"

CRM=""; CPID=""
for p in $(pgrep -f 'node'); do
  cwd=$(readlink -f /proc/$p/cwd 2>/dev/null) || continue
  for a in $(tr '\0' '\n' < /proc/$p/cmdline 2>/dev/null | grep 'server\.js$'); do
    case "$a" in /*) f="$a";; *) f="$cwd/$a";; esac
    if grep -qs 'ServisKC server' "$f"; then CRM=$(dirname "$(readlink -f "$f")"); CPID=$p; fi
  done
done
[ -n "$CRM" ] || die "Не нашёл запущенный CRM (ServisKC server.js) — пришлите вывод: ps aux | grep node"
say "CRM: $CRM (процесс $CPID)"

# --- 2. ключ ---
read -rsp "Вставьте Secret key виджета kepler-zayavki и нажмите Enter: " S; echo
S=$(printf '%s' "$S" | tr -dc 'A-Za-z0-9_-')
case "$S" in 0x4*) ;; *) die "Это не ключ (должен начинаться с 0x4). Ничего не изменено.";; esac
[ ${#S} -ge 30 ] && [ ${#S} -le 80 ] || die "Странная длина ключа (${#S}) — похоже, это Site key. Ничего не изменено."

# --- 3. kepler.by: заявки из форм ---
mkdir -p "$WP/mu-plugins"
G=$(stat -c %G "$WP")
( umask 027; printf '%s\n' "$S" > "$WP/kpl-turnstile.secret" ); chgrp "$G" "$WP/kpl-turnstile.secret"; chmod 640 "$WP/kpl-turnstile.secret"
echo "$PLUGIN_B64" | base64 -d > "$WP/mu-plugins/kpl-antibot.php"; chown --reference="$WP" "$WP/mu-plugins/kpl-antibot.php"
if command -v php >/dev/null && ! php -l "$WP/mu-plugins/kpl-antibot.php" >/dev/null; then rm -f "$WP/mu-plugins/kpl-antibot.php"; die "Ошибка в файле проверки — убрал, сайт как раньше"; fi
sleep 1
CODE=$(curl -s -o /dev/null -w '%{http_code}' 'https://kepler.by/?rest_route=/')
if [ "$CODE" != 200 ]; then rm -f "$WP/mu-plugins/kpl-antibot.php"; die "kepler.by после изменения ответил $CODE — проверку убрал, всё как раньше. Пришлите этот вывод."; fi
T=$(curl -s -w ' HTTP%{http_code}' -X POST 'https://kepler.by/?rest_route=/kpl/v1/send' -H 'Content-Type: application/json' --data-binary '{"sid":"antibottest0000000000000","text":"📝 Заявка с сайта (ТЕСТ антибота — не обрабатывать)"}')
case "$T" in *captcha*HTTP403*) say "kepler.by: ГОТОВО — заявка без проверки «не робот» отклонена";; *) echo "!! kepler.by: проверка не сработала, ответ: $T (если пришла тестовая заявка — удалите её)";; esac

# --- 4. crm.kepler.by: вход ---
( umask 077; printf '%s\n' "$S" > "$CRM/store/turnstile.secret" ); chown --reference="$CRM/store" "$CRM/store/turnstile.secret"
unset S
echo "$PATCH_B64" | base64 -d > /tmp/crm_patch.py
python3 /tmp/crm_patch.py "$CRM/server.js" || { rm -f "$CRM/store/turnstile.secret"; die "server.js не изменён — пришлите этот вывод"; }
rm -f /tmp/crm_patch.py
BK=$(ls -t "$CRM"/server.js.bak-antibot-* 2>/dev/null | head -1)
UNIT=$(ps -o unit= -p "$CPID" | tr -d ' ')
restart() {
  case "$UNIT" in *.service) case "$UNIT" in user@*|session-*) ;; *) systemctl restart "$UNIT"; return 0;; esac;; esac
  if command -v pm2 >/dev/null; then N=$(pm2 jlist 2>/dev/null | python3 -c "import sys,json;print(next((a['name'] for a in json.load(sys.stdin) if str(a.get('pid'))=='$CPID'),''))" 2>/dev/null); [ -n "$N" ] && { pm2 restart "$N" >/dev/null; return 0; }; fi
  return 1
}
if restart; then
  sleep 4
  L=$(curl -s https://crm.kepler.by/login)
  case "$L" in *cf-turnstile*) say "crm.kepler.by: ГОТОВО — на входе окно «не робот»";;
    *ServisKC*) echo "!! crm.kepler.by открывается, но окна нет — пришлите этот вывод";;
    *) [ -n "$BK" ] && cp "$BK" "$CRM/server.js"; rm -f "$CRM/store/turnstile.secret"; restart; die "crm.kepler.by не открылся — вернул прежний server.js. Пришлите этот вывод.";; esac
else
  echo "!! Не понял, как перезапускается CRM (процесс $CPID, unit '$UNIT'). server.js уже обновлён — перезапустите CRM как обычно."
fi
