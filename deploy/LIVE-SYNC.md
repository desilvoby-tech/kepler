# Выкладка kepler.by из GitHub (ветка live)

Сейчас живой сайт лежит только на сервере (`/var/www/kepler-static`) и правится руками.
После настройки любая правка в ветке `live` (папка `live/`) попадает на kepler.by за ≤5 минут.

## Разовая настройка (нужен компьютер Димы с SSH-ключом к 45.87.219.12)
1. Бэкап: `tar czf /root/kepler-backup-$(date +%F)-before-live-sync.tar.gz -C /var/www kepler-static`.
2. Проверить старую автовыкладку: `ls /etc/cron.d/ | grep kepler`. Если есть `kepler-static` — **выключить**
   (`mv /etc/cron.d/kepler-static /root/kepler-static.cron.off`): она собирает сайт из старой копии WordPress
   и затёрла бы все правки, сделанные на сервере.
3. Скопировать живой сайт в репозиторий: на компьютере
   `scp -r root@45.87.219.12:/var/www/kepler-static ./live`, затем в клоне репозитория на ветке `live`
   положить содержимое в `live/` и запушить. Проверить, что `live/assets/kplc-mobile.css` и `.js` на месте.
4. Установить скрипт: `install -m755 deploy/kepler-live-sync /usr/local/bin/kepler-live-sync`,
   cron: `echo '*/5 * * * * root /usr/local/bin/kepler-live-sync >>/var/log/kepler-live-sync.log 2>&1' > /etc/cron.d/kepler-live`.
5. Первый запуск вручную: `kepler-live-sync --force`, затем `tail /var/log/kepler-live-sync.log` и проверка сайта curl'ом.

## Защита
- Без `rsync --delete`: файлы, которых нет в `live/`, на сервере остаются (правило про `assets/kplc-mobile.*`).
- Не выкладывает, если нет `index.html`, `kplc-mobile.*` или страниц стало меньше 90%.
- Перед каждой выкладкой перезаписываемые файлы сохраняются в `/root/kepler-live-backups/<дата>` (30 последних).
