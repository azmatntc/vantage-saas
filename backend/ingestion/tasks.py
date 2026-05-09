import logging
from io import BytesIO
from datetime import datetime, timezone

import boto3
import pandas as pd
from celery import shared_task
from django.utils import timezone as django_timezone

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def process_csv_upload(self, data_source_id: str, s3_url: str):
    """
    Download a CSV from S3 and bulk-insert rows as RawDataEvents.
    Processes in 1,000-row chunks to avoid memory exhaustion.
    """
    from ingestion.models import DataSource, RawDataEvent

    try:
        source = DataSource.objects.get(id=data_source_id)
        source.status = 'syncing'
        source.save(update_fields=['status'])

        # Parse S3 URL: s3://bucket/key
        s3_url_stripped = s3_url.replace('s3://', '')
        bucket, key = s3_url_stripped.split('/', 1)

        s3 = boto3.client('s3')
        response = s3.get_object(Bucket=bucket, Key=key)
        body = response['Body'].read()

        chunk_iter = pd.read_csv(BytesIO(body), chunksize=1000)
        total_rows = 0

        for chunk in chunk_iter:
            chunk = chunk.where(pd.notnull(chunk), None)  # Replace NaN with None
            events = [
                RawDataEvent(
                    org=source.org,
                    source=source,
                    data=row.to_dict(),
                )
                for _, row in chunk.iterrows()
            ]
            RawDataEvent.objects.bulk_create(events, batch_size=500)
            total_rows += len(events)
            logger.info(f"Inserted {total_rows} rows for DataSource {data_source_id}")

        source.status = 'active'
        source.last_synced_at = django_timezone.now()
        source.save(update_fields=['status', 'last_synced_at'])

        logger.info(f"CSV upload complete for {data_source_id}: {total_rows} total rows")
        return {'status': 'success', 'rows_inserted': total_rows}

    except DataSource.DoesNotExist:
        logger.error(f"DataSource {data_source_id} not found")
        raise
    except Exception as exc:
        logger.error(f"process_csv_upload failed for {data_source_id}: {exc}")
        try:
            DataSource.objects.filter(id=data_source_id).update(status='error')
        except Exception:
            pass
        raise self.retry(exc=exc)


@shared_task(bind=True, max_retries=3, default_retry_delay=30)
def infer_schema(self, data_source_id: str):
    """
    Sample first 100 RawDataEvents for a source and infer column types.
    Saves result to DataSource.schema.
    """
    from ingestion.models import DataSource, RawDataEvent

    TYPE_MAP = {
        'datetime64[ns]': 'date',
        'float64': 'decimal',
        'int64': 'integer',
        'object': 'string',
        'bool': 'boolean',
    }

    try:
        source = DataSource.objects.get(id=data_source_id)
        events = RawDataEvent.objects.filter(source=source).order_by('created_at')[:100]

        if not events:
            logger.warning(f"No events found for DataSource {data_source_id}")
            return {'status': 'skipped', 'reason': 'no_data'}

        rows = [e.data for e in events]
        df = pd.DataFrame(rows)

        # Attempt type inference
        for col in df.columns:
            # Try parsing as date
            try:
                df[col] = pd.to_datetime(df[col])
            except (ValueError, TypeError):
                pass
            # Try parsing as numeric
            try:
                df[col] = pd.to_numeric(df[col])
            except (ValueError, TypeError):
                pass

        schema = {}
        for col in df.columns:
            dtype_str = str(df[col].dtype)
            # Normalize dtype string
            for key in TYPE_MAP:
                if dtype_str.startswith(key.replace('[ns]', '').replace('64', '')):
                    schema[col] = TYPE_MAP.get(dtype_str, TYPE_MAP.get(key, 'string'))
                    break
            else:
                schema[col] = TYPE_MAP.get(dtype_str, 'string')

        source.schema = schema
        source.save(update_fields=['schema'])
        logger.info(f"Schema inferred for {data_source_id}: {schema}")
        return {'status': 'success', 'schema': schema}

    except DataSource.DoesNotExist:
        logger.error(f"DataSource {data_source_id} not found")
        raise
    except Exception as exc:
        logger.error(f"infer_schema failed for {data_source_id}: {exc}")
        raise self.retry(exc=exc)
