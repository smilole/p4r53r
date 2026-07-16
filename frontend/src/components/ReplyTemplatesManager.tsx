import AddIcon from "@mui/icons-material/Add";
import DeleteIcon from "@mui/icons-material/Delete";
import {
  Alert,
  Box,
  Button,
  CircularProgress,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  FormControlLabel,
  IconButton,
  Paper,
  Stack,
  Switch,
  TextField,
  Typography,
} from "@mui/material";
import { useEffect, useState } from "react";

import {
  ReplyTemplate,
  createReplyTemplate,
  deleteReplyTemplate,
  fetchReplyTemplates,
  updateReplyTemplate,
} from "../api/replyTemplates";
import ConfirmDialog from "./ConfirmDialog";

function getErrorMessage(error: unknown): string {
  if (error instanceof Error) {
    return error.message;
  }
  return "Request failed";
}

interface TemplateFormState {
  name: string;
  body: string;
}

const EMPTY_FORM: TemplateFormState = { name: "", body: "" };

export function ReplyTemplatesManager() {
  const [templates, setTemplates] = useState<ReplyTemplate[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  const [dialogOpen, setDialogOpen] = useState(false);
  const [formState, setFormState] = useState<TemplateFormState>(EMPTY_FORM);
  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState<string | null>(null);

  const [togglingId, setTogglingId] = useState<number | null>(null);
  const [toggleError, setToggleError] = useState<string | null>(null);

  const [deleteTargetId, setDeleteTargetId] = useState<number | null>(null);
  const [deleteLoading, setDeleteLoading] = useState(false);
  const [deleteError, setDeleteError] = useState<string | null>(null);

  useEffect(() => {
    let isActive = true;

    const load = async () => {
      setLoading(true);
      setLoadError(null);

      try {
        const result = await fetchReplyTemplates();
        if (isActive) {
          setTemplates(result);
        }
      } catch (error) {
        if (isActive) {
          setLoadError(getErrorMessage(error));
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

  const handleOpenDialog = () => {
    setFormState(EMPTY_FORM);
    setSaveError(null);
    setDialogOpen(true);
  };

  const handleCloseDialog = () => {
    if (saving) {
      return;
    }
    setDialogOpen(false);
  };

  const handleCreateTemplate = async () => {
    if (!formState.name.trim() || !formState.body.trim()) {
      setSaveError("Название и текст шаблона обязательны.");
      return;
    }

    setSaving(true);
    setSaveError(null);

    try {
      const created = await createReplyTemplate(formState.name.trim(), formState.body);
      setTemplates((current) => [created, ...current]);
      setDialogOpen(false);
    } catch (error) {
      setSaveError(getErrorMessage(error));
    } finally {
      setSaving(false);
    }
  };

  const handleToggleActive = async (template: ReplyTemplate) => {
    setTogglingId(template.id);
    setToggleError(null);

    try {
      const updated = await updateReplyTemplate(
        template.id,
        template.name,
        template.body,
        !template.is_active,
      );
      setTemplates((current) =>
        current.map((item) => (item.id === updated.id ? updated : item)),
      );
    } catch (error) {
      setToggleError(getErrorMessage(error));
    } finally {
      setTogglingId(null);
    }
  };

  const handleDeleteButtonClick = (id: number) => {
    setDeleteError(null);
    setDeleteTargetId(id);
  };

  const handleCancelDelete = () => {
    if (deleteLoading) {
      return;
    }
    setDeleteTargetId(null);
  };

  const handleConfirmDelete = async () => {
    if (deleteTargetId === null) {
      return;
    }

    setDeleteLoading(true);
    setDeleteError(null);

    try {
      await deleteReplyTemplate(deleteTargetId);
      setTemplates((current) => current.filter((item) => item.id !== deleteTargetId));
      setDeleteTargetId(null);
    } catch (error) {
      setDeleteError(getErrorMessage(error));
    } finally {
      setDeleteLoading(false);
    }
  };

  return (
    <Stack spacing={3}>
      <Stack alignItems={{ sm: "center" }} direction={{ xs: "column", sm: "row" }} justifyContent="space-between" spacing={2}>
        <Box>
          <Typography component="h1" variant="h4">
            Reply Templates
          </Typography>
          <Typography color="text.secondary" variant="body1">
            Available placeholders: {"{sender_name}"}, {"{chat_title}"}, {"{category}"}
          </Typography>
        </Box>
        <Button onClick={handleOpenDialog} startIcon={<AddIcon />} variant="contained">
          Добавить шаблон
        </Button>
      </Stack>

      {loadError ? <Alert severity="error">{loadError}</Alert> : null}
      {toggleError ? <Alert severity="error">{toggleError}</Alert> : null}
      {deleteError ? <Alert severity="error">{deleteError}</Alert> : null}

      {loading ? (
        <Stack alignItems="center" justifyContent="center" sx={{ minHeight: 200 }}>
          <CircularProgress />
        </Stack>
      ) : templates.length === 0 ? (
        <Typography color="text.secondary" variant="body2">
          Шаблонов пока нет.
        </Typography>
      ) : (
        <Stack spacing={2}>
          {templates.map((template) => (
            <Paper key={template.id} sx={{ p: 2 }} variant="outlined">
              <Stack direction={{ xs: "column", md: "row" }} spacing={2}>
                <Box sx={{ flexGrow: 1 }}>
                  <Typography variant="subtitle1">{template.name}</Typography>
                  <Typography color="text.secondary" sx={{ whiteSpace: "pre-wrap" }} variant="body2">
                    {template.body}
                  </Typography>
                </Box>
                <Stack alignItems="center" direction="row" spacing={1}>
                  <FormControlLabel
                    control={
                      <Switch
                        checked={template.is_active}
                        disabled={togglingId === template.id}
                        onChange={() => void handleToggleActive(template)}
                      />
                    }
                    label="Активен"
                  />
                  <IconButton
                    aria-label="Delete template"
                    color="error"
                    onClick={() => handleDeleteButtonClick(template.id)}
                  >
                    <DeleteIcon />
                  </IconButton>
                </Stack>
              </Stack>
            </Paper>
          ))}
        </Stack>
      )}

      <Dialog fullWidth maxWidth="sm" onClose={handleCloseDialog} open={dialogOpen}>
        <DialogTitle>Новый шаблон</DialogTitle>
        <DialogContent>
          <Stack spacing={2} sx={{ pt: 1 }}>
            {saveError ? <Alert severity="error">{saveError}</Alert> : null}
            <TextField
              fullWidth
              label="Название"
              onChange={(event) => setFormState((current) => ({ ...current, name: event.target.value }))}
              value={formState.name}
            />
            <TextField
              fullWidth
              helperText="Доступные плейсхолдеры: {sender_name}, {chat_title}, {category}"
              label="Текст шаблона"
              minRows={4}
              multiline
              onChange={(event) => setFormState((current) => ({ ...current, body: event.target.value }))}
              value={formState.body}
            />
          </Stack>
        </DialogContent>
        <DialogActions>
          <Button disabled={saving} onClick={handleCloseDialog}>
            Отмена
          </Button>
          <Button disabled={saving} onClick={() => void handleCreateTemplate()} variant="contained">
            {saving ? "Сохранение..." : "Создать"}
          </Button>
        </DialogActions>
      </Dialog>

      <ConfirmDialog
        description="Шаблон будет удалён без возможности восстановления."
        loading={deleteLoading}
        onCancel={handleCancelDelete}
        onConfirm={() => void handleConfirmDelete()}
        open={deleteTargetId !== null}
        title="Удалить шаблон?"
      />
    </Stack>
  );
}

export default ReplyTemplatesManager;