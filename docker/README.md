# Deploy AIKON using Docker 🐳

For instructions check [Complete deploy documentation](https://github.com/Aikon-platform/aikon/wiki/Docker-deploy)

## Install

Pre-requisites:
- Python (`alias python=python3`)
- Docker
- Nginx

```bash
python scripts/generate_env.py --mode prod
python install.py --mode prod --no-api
```

Convienient aliases:

```bash
alias wlog="docker logs aikon-web-1"
alias alog="docker logs aikon-aiiinotate-1"
alias mlog="docker logs aikon-mongo-1"
alias nlog="docker logs aikon-nginx-1"
alias clog="docker logs aikon-cantaloupe-1"
alias dlog="docker logs aikon-db-1"
alias rlog="docker logs aikon-redis-1"

alias web="docker exec -it aikon-web-1 bash"
alias manage="docker exec -it aikon-web-1 /home/aikon/.venv/bin/python /home/aikon/app/manage.py"
alias dbshell="django dbshell"
alias psql="docker exec -it aikon-db-1 psql -U admin aikon_admin"
```

## Update

```bash
git pull
python run.py build
```
