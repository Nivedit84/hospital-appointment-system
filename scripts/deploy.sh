
#!/usr/bin/env bash
set -euo pipefail

BRANCH="$1"
COMMIT_SHA="$2"
REGISTRY="$3"
REGION="$4"
REPO="/home/ubuntu/hospital-appointment-system"
RELEASES="/var/lib/hospital/releases"

mkdir -p "$RELEASES"
chmod 700 "$RELEASES"

cd "$REPO"

sudo -u ubuntu git fetch origin dev stage main
sudo -u ubuntu git checkout --detach "$COMMIT_SHA"

case "$BRANCH" in
    dev)
        PROJECT="hospital-appointment-system"
        ENV_FILE="$REPO/.env"
        APP_PORT=8080

        BACKEND_IMAGE="$5"
        FRONTEND_IMAGE="$6"
        ;;

    stage)
        PROJECT="hospital-stage"
        ENV_FILE="/home/ubuntu/hospital-environments/stage.env"
        APP_PORT=8081

        SOURCE_SHA=$(git rev-parse "$COMMIT_SHA^2")

        git diff --quiet "$SOURCE_SHA" "$COMMIT_SHA"

        source "$RELEASES/dev-$SOURCE_SHA.env"
        ;;

    main)
        PROJECT="hospital-prod"
        ENV_FILE="/home/ubuntu/hospital-environments/prod.env"
        APP_PORT=8082

        SOURCE_SHA=$(git rev-parse "$COMMIT_SHA^2")

        git diff --quiet "$SOURCE_SHA" "$COMMIT_SHA"

        source "$RELEASES/stage-$SOURCE_SHA.env"
        ;;

    *)
        echo "Unsupported branch: $BRANCH"
        exit 1
        ;;
esac

export APP_PORT BACKEND_IMAGE FRONTEND_IMAGE
export IMAGE_TAG="$COMMIT_SHA"
export ECR_REGISTRY="$REGISTRY"

aws ecr get-login-password --region "$REGION" |
    docker login --username AWS --password-stdin "$REGISTRY"

compose() {
    docker compose \
        --project-name "$PROJECT" \
        --env-file "$ENV_FILE" \
        -f docker-compose.prod.yml "$@"
}

compose pull
compose up -d --wait

compose exec -T backend python manage.py migrate --noinput < /dev/null
compose exec -T backend python manage.py seed_roles < /dev/null

curl -fsS --retry 5 --retry-delay 3 --retry-all-errors \
    "http://localhost:$APP_PORT/" -o /dev/null

curl -fsS --retry 5 --retry-delay 3 --retry-all-errors \
    "http://localhost:$APP_PORT/api/doctors/" -o /dev/null

compose ps

# Record only successfully deployed releases
printf 'BACKEND_IMAGE=%s\nFRONTEND_IMAGE=%s\n' \
    "$BACKEND_IMAGE" "$FRONTEND_IMAGE" \
    > "$RELEASES/$BRANCH-$COMMIT_SHA.env"
test -s "$RELEASES/$BRANCH-$COMMIT_SHA.env"

echo "Release manifest generated:"
cat "$RELEASES/$BRANCH-$COMMIT_SHA.env"
echo "$BRANCH deployment successful"
