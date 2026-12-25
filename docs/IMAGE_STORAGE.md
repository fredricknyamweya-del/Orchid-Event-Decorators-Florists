# Image Storage and CDN

The product image uploader uses local storage in development and private Amazon S3 buckets with CloudFront in production. The API signs a short-lived S3 form upload, then reads and verifies the staged object, removes metadata by decoding/re-encoding it, and copies the normalized image to the private asset bucket. Product responses contain a CloudFront URL; the database stores the S3 object key in `media_assets.storage_key`.

## AWS Resources

Deploy the included CloudFormation stack. It creates:

- A private upload bucket with browser CORS restricted to the configured frontend origin and a one-day lifecycle for `staging/` objects.
- A separate private, versioned asset bucket. CloudFront is the only principal allowed to read it.
- A CloudFront distribution using Origin Access Control and HTTPS-only viewer access.
- A managed policy with only the S3 operations the API needs for the staging and `products/` prefixes.

```bash
aws cloudformation deploy \
  --template-file deploy/aws/media-storage.yaml \
  --stack-name orchid-media-production \
  --parameter-overrides FrontendOrigin=https://shop.example.com \
  --capabilities CAPABILITY_NAMED_IAM
```

Wait for CloudFront deployment to finish, then get the outputs:

```bash
aws cloudformation describe-stacks \
  --stack-name orchid-media-production \
  --query 'Stacks[0].Outputs'
```

Attach the `MediaApiAccessPolicyArn` policy to the API's AWS role or dedicated IAM principal. Prefer an instance/task role where the backend runs on AWS. For Render or another non-AWS host, store rotated credentials for a dedicated IAM principal in that platform's secret manager; do not put credentials in the repository or frontend. The backend uses boto3's normal credential chain.

## Backend Configuration

Set these variables in the production backend environment:

| Variable | Value |
| --- | --- |
| `MEDIA_STORAGE_PROVIDER` | `s3` |
| `S3_REGION` | AWS region containing the buckets |
| `S3_UPLOAD_BUCKET` | CloudFormation `UploadBucketName` output |
| `S3_ASSET_BUCKET` | CloudFormation `AssetBucketName` output |
| `CDN_BASE_URL` | CloudFormation `CdnBaseUrl` output, without a trailing slash |
| `MEDIA_UPLOAD_TTL_SECONDS` | Optional; defaults to `300`, allowed range is 60-900 seconds |

`S3_ENDPOINT_URL` is optional and intended for S3-compatible development services. Do not configure it for AWS S3. `UPLOAD_DIR` remains the local development storage path. Production startup requires S3 mode, both bucket names, and an HTTPS CDN base URL.

The stack's S3 CORS origin must exactly match the browser's frontend origin, without a trailing slash. If the origin changes, update the CloudFormation parameter and redeploy. The browser only needs `POST` to the staging bucket; the asset bucket does not need browser CORS because it is served as ordinary CDN images.

## Database and Runtime

Install the updated backend requirements and apply the upload-intent migration:

```bash
cd backend
pip install -r requirements.txt
alembic upgrade head
```

The API uses the host's IAM credentials to create presigned POSTs, read staging objects, write normalized product objects, and remove unused objects. It never grants the browser AWS credentials or public S3 access. The presigned form binds the object key, MIME type, and 5 MB maximum; the completion endpoint checks size and decoded image type again, rejects animated or oversized-dimension images, strips metadata, and creates the `MediaAsset` row only after publishing succeeds.

The browser flow is:

1. Authenticated admin requests an upload intent; CSRF checks apply.
2. Browser posts the file to the short-lived S3 form with credentials omitted.
3. Authenticated admin asks the API to complete the upload.
4. API validates and normalizes the staged object, copies it to the private asset bucket, records its metadata, and deletes the staging object.
5. Product save associates the generated CDN URL with the matching `MediaAsset`; arbitrary CDN URLs without a matching asset are rejected.

Run the existing cleanup command daily from the backend environment to remove expired intents and unreferenced/deleted media objects:

```bash
flask --app app.main orphan-files
```

The staging bucket lifecycle is a backstop if the cleanup command does not run. Product object keys are unique and immutable, so the CDN can cache them for one year. Replacing a product image creates a new key; old unreferenced assets are cleaned by the command.

## Local Development

Keep `MEDIA_STORAGE_PROVIDER=local` and run the backend as before. The existing multipart upload endpoint remains available locally and uses the same content validation and normalization. No AWS credentials or CloudFront distribution are needed for local tests.
