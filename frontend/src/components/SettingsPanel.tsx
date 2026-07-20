import {
  Alert,
  Box,
  CircularProgress,
  FormControlLabel,
  Paper,
  Stack,
  Switch,
  Typography,
} from "@mui/material";
import { useEffect, useState } from "react";

import { fetchAppSettings, updateAppSettings } from "../api/appSettings";

function getErrorMessage(error: unknown): string {
  if (error instanceof Error) {
    return error.message;
  }
  return "Request failed";
}

export function SettingsPanel() {
  const [autoReplyEnabled, setAutoReplyEnabled] = useState(false);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let isActive = true;

    const load = async () => {
      setLoading(true);
      setError(null);

      try {
        const settings = await fetchAppSettings();
        if (isActive) {
          setAutoReplyEnabled(settings.auto_reply_enabled);
        }
      } catch (loadError) {
        if (isActive) {
          setError(getErrorMessage(loadError));
        }
      } finally {
        if (isActive) {
          setLoading(false);
        }
      }
    };

    void load();

    return () => {
      isActive = false;
    };
  }, []);

  const handleToggle = async () => {
    const nextValue = !autoReplyEnabled;
    setSaving(true);
    setError(null);

    try {
      const settings = await updateAppSettings(nextValue);
      setAutoReplyEnabled(settings.auto_reply_enabled);
    } catch (toggleError) {
      setError(getErrorMessage(toggleError));
    } finally {
      setSaving(false);
    }
  };

  return (
    <Stack spacing={3}>
      <Box>
        <Typography component="h1" variant="h4">
          Settings
        </Typography>
        <Typography color="text.secondary" variant="body1">
          Project-wide behavior configuration.
        </Typography>
      </Box>

      {error ? <Alert severity="error">{error}</Alert> : null}

      <Paper sx={{ p: 3 }} variant="outlined">
        {loading ? (
          <Stack alignItems="center" direction="row" spacing={2}>
            <CircularProgress size={20} />
            <Typography color="text.secondary" variant="body2">
              Loading settings...
            </Typography>
          </Stack>
        ) : (
          <FormControlLabel
            control={
              <Switch checked={autoReplyEnabled} disabled={saving} onChange={() => void handleToggle()} />
            }
            label={
              <Box>
                <Typography variant="body1">Автоматический ответ на лиды</Typography>
                <Typography color="text.secondary" variant="body2">
                  Если включено, система отправит случайный активный шаблон через
                  1–5 минут после появления нового лида, если человек не ответил сам.
                </Typography>
              </Box>
            }
          />
        )}
      </Paper>
    </Stack>
  );
}

export default SettingsPanel;