-- Fix search_path security warning for cleanup function
CREATE OR REPLACE FUNCTION cleanup_expired_confirmations()
RETURNS void
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = public
AS $$
BEGIN
    DELETE FROM email_confirmations
    WHERE expires_at < NOW() AND confirmed = FALSE;
END;
$$;

COMMENT ON FUNCTION cleanup_expired_confirmations IS 'Removes expired unconfirmed email tokens';;
