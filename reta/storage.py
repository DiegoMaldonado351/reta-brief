"""
Optional Supabase storage layer.

Database schema (run once in Supabase SQL editor):

  CREATE TABLE briefs (
    id           uuid DEFAULT gen_random_uuid() PRIMARY KEY,
    created_at   timestamptz DEFAULT now(),
    transcript   text NOT NULL,
    brief        jsonb NOT NULL,
    prompt_ver   text NOT NULL
  );

  -- Row-level security: restrict rows to the authenticated user.
  -- Add a user_id column and update the policy if you need per-user isolation:
  --
  --   ALTER TABLE briefs ADD COLUMN user_id uuid REFERENCES auth.users(id);
  --   ALTER TABLE briefs ENABLE ROW LEVEL SECURITY;
  --   CREATE POLICY "Users see own briefs"
  --     ON briefs FOR ALL
  --     USING (auth.uid() = user_id);

If SUPABASE_URL and SUPABASE_SERVICE_KEY are not set, or if the supabase
package is not installed, save_brief() returns None silently.
"""

import json
import os
from typing import Optional

from .models import Brief


def save_brief(transcript: str, brief: Brief, prompt_version: str) -> Optional[str]:
    """
    Persist a brief to Supabase.

    Returns the inserted row's id string, or None if storage is not configured.
    """
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_SERVICE_KEY")
    if not url or not key:
        return None

    try:
        from supabase import create_client  # type: ignore[import]
    except ImportError:
        return None

    sb = create_client(url, key)
    result = (
        sb.table("briefs")
        .insert(
            {
                "transcript": transcript,
                "brief": json.loads(brief.model_dump_json()),
                "prompt_ver": prompt_version,
            }
        )
        .execute()
    )
    if result.data:
        return result.data[0].get("id")
    return None
