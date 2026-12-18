container=tac_proxy
img=tomkat/tac_proxy

docker container stop $container
docker container rm $container 

docker run -dt \
    -p 8001:8001 \
    -e PORT=8001 \
    --env-file=.env \
    --name=$container \
    -e TZ=Europe/Kyiv \
    --restart=always \
    $img
