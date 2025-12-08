-- Gym Tracker Database Schema
-- Migration 002: Row Level Security (RLS) Policies

-- Enable Row Level Security on all tables
ALTER TABLE exercises ENABLE ROW LEVEL SECURITY;
ALTER TABLE workout_templates ENABLE ROW LEVEL SECURITY;
ALTER TABLE template_exercises ENABLE ROW LEVEL SECURITY;
ALTER TABLE workout_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE session_exercises ENABLE ROW LEVEL SECURITY;
ALTER TABLE exercise_sets ENABLE ROW LEVEL SECURITY;

-- Exercises RLS Policies
-- Users can only see their own exercises
CREATE POLICY exercises_select_policy ON exercises
  FOR SELECT
  USING (auth.uid() = user_id);

-- Users can only insert their own exercises
CREATE POLICY exercises_insert_policy ON exercises
  FOR INSERT
  WITH CHECK (auth.uid() = user_id);

-- Users can only update their own exercises
CREATE POLICY exercises_update_policy ON exercises
  FOR UPDATE
  USING (auth.uid() = user_id)
  WITH CHECK (auth.uid() = user_id);

-- Users can only delete their own exercises
CREATE POLICY exercises_delete_policy ON exercises
  FOR DELETE
  USING (auth.uid() = user_id);

-- Workout Templates RLS Policies
-- Users can only see their own templates
CREATE POLICY workout_templates_select_policy ON workout_templates
  FOR SELECT
  USING (auth.uid() = user_id);

-- Users can only insert their own templates
CREATE POLICY workout_templates_insert_policy ON workout_templates
  FOR INSERT
  WITH CHECK (auth.uid() = user_id);

-- Users can only update their own templates
CREATE POLICY workout_templates_update_policy ON workout_templates
  FOR UPDATE
  USING (auth.uid() = user_id)
  WITH CHECK (auth.uid() = user_id);

-- Users can only delete their own templates
CREATE POLICY workout_templates_delete_policy ON workout_templates
  FOR DELETE
  USING (auth.uid() = user_id);

-- Template Exercises RLS Policies
-- Users can only see template exercises for their own templates
CREATE POLICY template_exercises_select_policy ON template_exercises
  FOR SELECT
  USING (
    EXISTS (
      SELECT 1 FROM workout_templates
      WHERE workout_templates.id = template_exercises.template_id
      AND workout_templates.user_id = auth.uid()
    )
  );

-- Users can only insert template exercises for their own templates
CREATE POLICY template_exercises_insert_policy ON template_exercises
  FOR INSERT
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM workout_templates
      WHERE workout_templates.id = template_exercises.template_id
      AND workout_templates.user_id = auth.uid()
    )
  );

-- Users can only update template exercises for their own templates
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

-- Users can only delete template exercises for their own templates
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
-- Users can only see their own sessions
CREATE POLICY workout_sessions_select_policy ON workout_sessions
  FOR SELECT
  USING (auth.uid() = user_id);

-- Users can only insert their own sessions
CREATE POLICY workout_sessions_insert_policy ON workout_sessions
  FOR INSERT
  WITH CHECK (auth.uid() = user_id);

-- Users can only update their own sessions
CREATE POLICY workout_sessions_update_policy ON workout_sessions
  FOR UPDATE
  USING (auth.uid() = user_id)
  WITH CHECK (auth.uid() = user_id);

-- Users can only delete their own sessions
CREATE POLICY workout_sessions_delete_policy ON workout_sessions
  FOR DELETE
  USING (auth.uid() = user_id);

-- Session Exercises RLS Policies
-- Users can only see session exercises for their own sessions
CREATE POLICY session_exercises_select_policy ON session_exercises
  FOR SELECT
  USING (
    EXISTS (
      SELECT 1 FROM workout_sessions
      WHERE workout_sessions.id = session_exercises.session_id
      AND workout_sessions.user_id = auth.uid()
    )
  );

-- Users can only insert session exercises for their own sessions
CREATE POLICY session_exercises_insert_policy ON session_exercises
  FOR INSERT
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM workout_sessions
      WHERE workout_sessions.id = session_exercises.session_id
      AND workout_sessions.user_id = auth.uid()
    )
  );

-- Users can only update session exercises for their own sessions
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

-- Users can only delete session exercises for their own sessions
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
-- Users can only see sets for their own session exercises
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

-- Users can only insert sets for their own session exercises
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

-- Users can only update sets for their own session exercises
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

-- Users can only delete sets for their own session exercises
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
