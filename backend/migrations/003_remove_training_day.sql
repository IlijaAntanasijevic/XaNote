-- Migration: Remove training_day column from workout_templates table
-- This field is no longer needed as templates are identified by name only

-- Remove the training_day column
ALTER TABLE workout_templates DROP COLUMN IF EXISTS training_day;

-- Note: This migration is safe to run as it only removes a column
-- Historical data in workout_sessions is preserved
