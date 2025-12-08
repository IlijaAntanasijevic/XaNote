-- Gym Tracker Database Schema
-- Migration: Initial Schema Creation with RLS

-- ============================================================================
-- TABLES
-- ============================================================================

-- Exercises table
CREATE TABLE IF NOT EXISTS exercises (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  name VARCHAR(255) NOT NULL,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  CONSTRAINT exercises_name_not_empty CHECK (LENGTH(TRIM(name)) > 0)
);
-- Workout templates table
CREATE TABLE IF NOT EXISTS workout_templates (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  name VARCHAR(255) NOT NULL,
  training_day VARCHAR(100),
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  CONSTRAINT templates_name_not_empty CHECK (LENGTH(TRIM(name)) > 0)
);
-- Template exercises junction table
CREATE TABLE IF NOT EXISTS template_exercises (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  template_id UUID NOT NULL REFERENCES workout_templates(id) ON DELETE CASCADE,
  exercise_id UUID NOT NULL REFERENCES exercises(id) ON DELETE CASCADE,
  order_index INTEGER NOT NULL,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  CONSTRAINT template_exercises_order_positive CHECK (order_index >= 0),
  CONSTRAINT template_exercises_unique_order UNIQUE (template_id, order_index)
);
-- Workout sessions table
CREATE TABLE IF NOT EXISTS workout_sessions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  template_id UUID REFERENCES workout_templates(id) ON DELETE SET NULL,
  started_at TIMESTAMP WITH TIME ZONE NOT NULL,
  completed_at TIMESTAMP WITH TIME ZONE,
  status VARCHAR(20) NOT NULL DEFAULT 'active',
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  CONSTRAINT sessions_status_valid CHECK (status IN ('active', 'completed', 'cancelled')),
  CONSTRAINT sessions_completed_after_start CHECK (completed_at IS NULL OR completed_at >= started_at)
);
-- Session exercises table
CREATE TABLE IF NOT EXISTS session_exercises (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  session_id UUID NOT NULL REFERENCES workout_sessions(id) ON DELETE CASCADE,
  exercise_id UUID NOT NULL REFERENCES exercises(id) ON DELETE CASCADE,
  order_index INTEGER NOT NULL,
  needs_progression BOOLEAN DEFAULT FALSE,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  CONSTRAINT session_exercises_order_positive CHECK (order_index >= 0),
  CONSTRAINT session_exercises_unique_order UNIQUE (session_id, order_index)
);
-- Exercise sets table
CREATE TABLE IF NOT EXISTS exercise_sets (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  session_exercise_id UUID NOT NULL REFERENCES session_exercises(id) ON DELETE CASCADE,
  set_number INTEGER NOT NULL,
  weight DECIMAL(6,2) NOT NULL,
  reps INTEGER NOT NULL,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  CONSTRAINT sets_number_positive CHECK (set_number > 0),
  CONSTRAINT sets_weight_non_negative CHECK (weight >= 0),
  CONSTRAINT sets_reps_positive CHECK (reps > 0)
);
-- ============================================================================
-- INDEXES
-- ============================================================================

CREATE INDEX IF NOT EXISTS idx_exercises_user_id ON exercises(user_id);
CREATE INDEX IF NOT EXISTS idx_exercises_name ON exercises(name);
CREATE INDEX IF NOT EXISTS idx_exercises_user_name ON exercises(user_id, name);
CREATE INDEX IF NOT EXISTS idx_workout_templates_user_id ON workout_templates(user_id);
CREATE INDEX IF NOT EXISTS idx_workout_templates_training_day ON workout_templates(training_day);
CREATE INDEX IF NOT EXISTS idx_template_exercises_template_id ON template_exercises(template_id);
CREATE INDEX IF NOT EXISTS idx_template_exercises_exercise_id ON template_exercises(exercise_id);
CREATE INDEX IF NOT EXISTS idx_template_exercises_order ON template_exercises(template_id, order_index);
CREATE INDEX IF NOT EXISTS idx_workout_sessions_user_id ON workout_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_workout_sessions_status ON workout_sessions(status);
CREATE INDEX IF NOT EXISTS idx_workout_sessions_user_status ON workout_sessions(user_id, status);
CREATE INDEX IF NOT EXISTS idx_workout_sessions_started_at ON workout_sessions(started_at DESC);
CREATE INDEX IF NOT EXISTS idx_workout_sessions_template_id ON workout_sessions(template_id);
CREATE INDEX IF NOT EXISTS idx_session_exercises_session_id ON session_exercises(session_id);
CREATE INDEX IF NOT EXISTS idx_session_exercises_exercise_id ON session_exercises(exercise_id);
CREATE INDEX IF NOT EXISTS idx_session_exercises_order ON session_exercises(session_id, order_index);
CREATE INDEX IF NOT EXISTS idx_exercise_sets_session_exercise_id ON exercise_sets(session_exercise_id);
CREATE INDEX IF NOT EXISTS idx_exercise_sets_created_at ON exercise_sets(created_at);
-- ============================================================================
-- TRIGGERS
-- ============================================================================

-- Create function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;
-- Create triggers for updated_at columns
DROP TRIGGER IF EXISTS update_exercises_updated_at ON exercises;
CREATE TRIGGER update_exercises_updated_at
  BEFORE UPDATE ON exercises
  FOR EACH ROW
  EXECUTE FUNCTION update_updated_at_column();
DROP TRIGGER IF EXISTS update_workout_templates_updated_at ON workout_templates;
CREATE TRIGGER update_workout_templates_updated_at
  BEFORE UPDATE ON workout_templates
  FOR EACH ROW
  EXECUTE FUNCTION update_updated_at_column();
DROP TRIGGER IF EXISTS update_workout_sessions_updated_at ON workout_sessions;
CREATE TRIGGER update_workout_sessions_updated_at
  BEFORE UPDATE ON workout_sessions
  FOR EACH ROW
  EXECUTE FUNCTION update_updated_at_column();
DROP TRIGGER IF EXISTS update_exercise_sets_updated_at ON exercise_sets;
CREATE TRIGGER update_exercise_sets_updated_at
  BEFORE UPDATE ON exercise_sets
  FOR EACH ROW
  EXECUTE FUNCTION update_updated_at_column();
-- ============================================================================
-- ROW LEVEL SECURITY (RLS)
-- ============================================================================

-- Enable Row Level Security on all tables
ALTER TABLE exercises ENABLE ROW LEVEL SECURITY;
ALTER TABLE workout_templates ENABLE ROW LEVEL SECURITY;
ALTER TABLE template_exercises ENABLE ROW LEVEL SECURITY;
ALTER TABLE workout_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE session_exercises ENABLE ROW LEVEL SECURITY;
ALTER TABLE exercise_sets ENABLE ROW LEVEL SECURITY;
-- Exercises RLS Policies
DROP POLICY IF EXISTS exercises_select_policy ON exercises;
CREATE POLICY exercises_select_policy ON exercises
  FOR SELECT
  USING (auth.uid() = user_id);
DROP POLICY IF EXISTS exercises_insert_policy ON exercises;
CREATE POLICY exercises_insert_policy ON exercises
  FOR INSERT
  WITH CHECK (auth.uid() = user_id);
DROP POLICY IF EXISTS exercises_update_policy ON exercises;
CREATE POLICY exercises_update_policy ON exercises
  FOR UPDATE
  USING (auth.uid() = user_id)
  WITH CHECK (auth.uid() = user_id);
DROP POLICY IF EXISTS exercises_delete_policy ON exercises;
CREATE POLICY exercises_delete_policy ON exercises
  FOR DELETE
  USING (auth.uid() = user_id);
-- Workout Templates RLS Policies
DROP POLICY IF EXISTS workout_templates_select_policy ON workout_templates;
CREATE POLICY workout_templates_select_policy ON workout_templates
  FOR SELECT
  USING (auth.uid() = user_id);
DROP POLICY IF EXISTS workout_templates_insert_policy ON workout_templates;
CREATE POLICY workout_templates_insert_policy ON workout_templates
  FOR INSERT
  WITH CHECK (auth.uid() = user_id);
DROP POLICY IF EXISTS workout_templates_update_policy ON workout_templates;
CREATE POLICY workout_templates_update_policy ON workout_templates
  FOR UPDATE
  USING (auth.uid() = user_id)
  WITH CHECK (auth.uid() = user_id);
DROP POLICY IF EXISTS workout_templates_delete_policy ON workout_templates;
CREATE POLICY workout_templates_delete_policy ON workout_templates
  FOR DELETE
  USING (auth.uid() = user_id);
-- Template Exercises RLS Policies
DROP POLICY IF EXISTS template_exercises_select_policy ON template_exercises;
CREATE POLICY template_exercises_select_policy ON template_exercises
  FOR SELECT
  USING (
    EXISTS (
      SELECT 1 FROM workout_templates
      WHERE workout_templates.id = template_exercises.template_id
      AND workout_templates.user_id = auth.uid()
    )
  );
DROP POLICY IF EXISTS template_exercises_insert_policy ON template_exercises;
CREATE POLICY template_exercises_insert_policy ON template_exercises
  FOR INSERT
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM workout_templates
      WHERE workout_templates.id = template_exercises.template_id
      AND workout_templates.user_id = auth.uid()
    )
  );
DROP POLICY IF EXISTS template_exercises_update_policy ON template_exercises;
CREATE POLICY template_exercises_update_policy ON template_exercises
  FOR UPDATE
  USING (
    EXISTS (
      SELECT 1 FROM workout_templates
      WHERE workout_templates.id = template_exercises.template_id
      AND workout_templates.user_id = auth.uid()
    )
  )
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM workout_templates
      WHERE workout_templates.id = template_exercises.template_id
      AND workout_templates.user_id = auth.uid()
    )
  );
DROP POLICY IF EXISTS template_exercises_delete_policy ON template_exercises;
CREATE POLICY template_exercises_delete_policy ON template_exercises
  FOR DELETE
  USING (
    EXISTS (
      SELECT 1 FROM workout_templates
      WHERE workout_templates.id = template_exercises.template_id
      AND workout_templates.user_id = auth.uid()
    )
  );
-- Workout Sessions RLS Policies
DROP POLICY IF EXISTS workout_sessions_select_policy ON workout_sessions;
CREATE POLICY workout_sessions_select_policy ON workout_sessions
  FOR SELECT
  USING (auth.uid() = user_id);
DROP POLICY IF EXISTS workout_sessions_insert_policy ON workout_sessions;
CREATE POLICY workout_sessions_insert_policy ON workout_sessions
  FOR INSERT
  WITH CHECK (auth.uid() = user_id);
DROP POLICY IF EXISTS workout_sessions_update_policy ON workout_sessions;
CREATE POLICY workout_sessions_update_policy ON workout_sessions
  FOR UPDATE
  USING (auth.uid() = user_id)
  WITH CHECK (auth.uid() = user_id);
DROP POLICY IF EXISTS workout_sessions_delete_policy ON workout_sessions;
CREATE POLICY workout_sessions_delete_policy ON workout_sessions
  FOR DELETE
  USING (auth.uid() = user_id);
-- Session Exercises RLS Policies
DROP POLICY IF EXISTS session_exercises_select_policy ON session_exercises;
CREATE POLICY session_exercises_select_policy ON session_exercises
  FOR SELECT
  USING (
    EXISTS (
      SELECT 1 FROM workout_sessions
      WHERE workout_sessions.id = session_exercises.session_id
      AND workout_sessions.user_id = auth.uid()
    )
  );
DROP POLICY IF EXISTS session_exercises_insert_policy ON session_exercises;
CREATE POLICY session_exercises_insert_policy ON session_exercises
  FOR INSERT
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM workout_sessions
      WHERE workout_sessions.id = session_exercises.session_id
      AND workout_sessions.user_id = auth.uid()
    )
  );
DROP POLICY IF EXISTS session_exercises_update_policy ON session_exercises;
CREATE POLICY session_exercises_update_policy ON session_exercises
  FOR UPDATE
  USING (
    EXISTS (
      SELECT 1 FROM workout_sessions
      WHERE workout_sessions.id = session_exercises.session_id
      AND workout_sessions.user_id = auth.uid()
    )
  )
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM workout_sessions
      WHERE workout_sessions.id = session_exercises.session_id
      AND workout_sessions.user_id = auth.uid()
    )
  );
DROP POLICY IF EXISTS session_exercises_delete_policy ON session_exercises;
CREATE POLICY session_exercises_delete_policy ON session_exercises
  FOR DELETE
  USING (
    EXISTS (
      SELECT 1 FROM workout_sessions
      WHERE workout_sessions.id = session_exercises.session_id
      AND workout_sessions.user_id = auth.uid()
    )
  );
-- Exercise Sets RLS Policies
DROP POLICY IF EXISTS exercise_sets_select_policy ON exercise_sets;
CREATE POLICY exercise_sets_select_policy ON exercise_sets
  FOR SELECT
  USING (
    EXISTS (
      SELECT 1 FROM session_exercises
      JOIN workout_sessions ON workout_sessions.id = session_exercises.session_id
      WHERE session_exercises.id = exercise_sets.session_exercise_id
      AND workout_sessions.user_id = auth.uid()
    )
  );
DROP POLICY IF EXISTS exercise_sets_insert_policy ON exercise_sets;
CREATE POLICY exercise_sets_insert_policy ON exercise_sets
  FOR INSERT
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM session_exercises
      JOIN workout_sessions ON workout_sessions.id = session_exercises.session_id
      WHERE session_exercises.id = exercise_sets.session_exercise_id
      AND workout_sessions.user_id = auth.uid()
    )
  );
DROP POLICY IF EXISTS exercise_sets_update_policy ON exercise_sets;
CREATE POLICY exercise_sets_update_policy ON exercise_sets
  FOR UPDATE
  USING (
    EXISTS (
      SELECT 1 FROM session_exercises
      JOIN workout_sessions ON workout_sessions.id = session_exercises.session_id
      WHERE session_exercises.id = exercise_sets.session_exercise_id
      AND workout_sessions.user_id = auth.uid()
    )
  )
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM session_exercises
      JOIN workout_sessions ON workout_sessions.id = session_exercises.session_id
      WHERE session_exercises.id = exercise_sets.session_exercise_id
      AND workout_sessions.user_id = auth.uid()
    )
  );
DROP POLICY IF EXISTS exercise_sets_delete_policy ON exercise_sets;
CREATE POLICY exercise_sets_delete_policy ON exercise_sets
  FOR DELETE
  USING (
    EXISTS (
      SELECT 1 FROM session_exercises
      JOIN workout_sessions ON workout_sessions.id = session_exercises.session_id
      WHERE session_exercises.id = exercise_sets.session_exercise_id
      AND workout_sessions.user_id = auth.uid()
    )
  );
