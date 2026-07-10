import {
  Alert,
  Box,
  Button,
  CircularProgress,
  List,
  ListItem,
  ListItemText,
  Paper,
  Stack,
  Typography,
} from "@mui/material";
import { useEffect, useMemo, useState } from "react";

import { Reply, fetchReplies, generateReplyVariants, sendReply } from "../api/leads";

interface LeadReplyPanelProps {
  leadId: number;
}

const SUCCESS_ALERT_TIMEOUT_MS = 3000;

function formatReplyDate(value: string): string {
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

function getErrorMessage(error: unknown): string {
  if (error instanceof Error) {
    return error.message;
  }

  return "Request failed";
}

export function LeadReplyPanel({ leadId }: LeadReplyPanelProps) {
  const [replies, setReplies] = useState<Reply[]>([]);
  const [replyVariants, setReplyVariants] = useState<string[]>([]);
  const [historyLoading, setHistoryLoading] = useState(true);
  const [historyError, setHistoryError] = useState<string | null>(null);
  const [generateLoading, setGenerateLoading] = useState(false);
  const [generateError, setGenerateError] = useState<string | null>(null);
  const [sendingVariant, setSendingVariant] = useState<string | null>(null);
  const [sendError, setSendError] = useState<string | null>(null);
  const [sendSuccess, setSendSuccess] = useState<string | null>(null);

  useEffect(() => {
    let isActive = true;

    const loadReplies = async () => {
      setHistoryLoading(true);
      setHistoryError(null);

      try {
        const response = await fetchReplies(leadId);

        if (isActive) {
          setReplies(response);
        }
      } catch (error) {
        if (isActive) {
          setHistoryError(getErrorMessage(error));
        }
      } finally {
        if (isActive) {
          setHistoryLoading(false);
        }
      }
    };

    void loadReplies();

    return () => {
      isActive = false;
    };
  }, [leadId]);

  useEffect(() => {
    if (!sendSuccess) {
      return undefined;
    }

    const timerId = window.setTimeout(() => {
      setSendSuccess(null);
    }, SUCCESS_ALERT_TIMEOUT_MS);

    return () => {
      window.clearTimeout(timerId);
    };
  }, [sendSuccess]);

  const hasVariants = useMemo(() => replyVariants.length > 0, [replyVariants]);

  const handleGenerateVariants = async () => {
    setGenerateLoading(true);
    setGenerateError(null);

    try {
      const variants = await generateReplyVariants(leadId);
      setReplyVariants(variants);
    } catch (error) {
      setGenerateError(getErrorMessage(error));
    } finally {
      setGenerateLoading(false);
    }
  };

  const handleSendReply = async (text: string) => {
    setSendingVariant(text);
    setSendError(null);
    setSendSuccess(null);

    try {
      const createdReply = await sendReply(leadId, text);
      setReplies((currentReplies) => [createdReply, ...currentReplies]);
      setSendSuccess("Reply sent successfully");
    } catch (error) {
      setSendError(getErrorMessage(error));
    } finally {
      setSendingVariant(null);
    }
  };

  return (
    <Stack spacing={3} sx={{ px: 2, py: 2.5 }}>
      <Stack direction={{ xs: "column", sm: "row" }} justifyContent="space-between" spacing={2}>
        <Box>
          <Typography variant="h6">Reply history</Typography>
          <Typography color="text.secondary" variant="body2">
            Generate and send replies without leaving the lead table.
          </Typography>
        </Box>

        <Button disabled={generateLoading} onClick={handleGenerateVariants} variant="contained">
          {generateLoading ? "Генерация..." : "Сгенерировать варианты"}
        </Button>
      </Stack>

      {sendSuccess ? <Alert severity="success">{sendSuccess}</Alert> : null}
      {sendError ? <Alert severity="error">{sendError}</Alert> : null}
      {generateError ? <Alert severity="error">{generateError}</Alert> : null}
      {historyError ? <Alert severity="error">{historyError}</Alert> : null}

      <Stack spacing={1.5}>
        <Typography variant="subtitle1">Generated variants</Typography>
        {generateLoading && !hasVariants ? (
          <Stack alignItems="center" direction="row" spacing={1.5}>
            <CircularProgress size={20} />
            <Typography color="text.secondary" variant="body2">
              Generating reply suggestions...
            </Typography>
          </Stack>
        ) : null}

        {hasVariants ? (
          <Stack spacing={1.5}>
            {replyVariants.map((variantText) => {
              const isSending = sendingVariant === variantText;

              return (
                <Paper key={variantText} sx={{ p: 2 }} variant="outlined">
                  <Stack direction={{ xs: "column", md: "row" }} spacing={2}>
                    <Typography sx={{ flexGrow: 1, whiteSpace: "pre-wrap" }} variant="body2">
                      {variantText}
                    </Typography>
                    <Box sx={{ alignSelf: { xs: "stretch", md: "flex-start" } }}>
                      <Button
                        disabled={isSending}
                        onClick={() => void handleSendReply(variantText)}
                        variant="contained"
                      >
                        {isSending ? "Отправка..." : "Отправить"}
                      </Button>
                    </Box>
                  </Stack>
                </Paper>
              );
            })}
          </Stack>
        ) : (
          <Typography color="text.secondary" variant="body2">
            No generated variants yet.
          </Typography>
        )}
      </Stack>

      <Stack spacing={1.5}>
        <Typography variant="subtitle1">Sent replies</Typography>
        {historyLoading ? (
          <Stack alignItems="center" direction="row" spacing={1.5}>
            <CircularProgress size={20} />
            <Typography color="text.secondary" variant="body2">
              Loading reply history...
            </Typography>
          </Stack>
        ) : replies.length > 0 ? (
          <List disablePadding>
            {replies.map((reply, index) => (
              <ListItem
                divider={index < replies.length - 1}
                key={reply.id}
                sx={{ alignItems: "flex-start", px: 0, py: 1.5 }}
              >
                <ListItemText
                  primary={reply.text}
                  primaryTypographyProps={{ sx: { whiteSpace: "pre-wrap" }, variant: "body2" }}
                  secondary={formatReplyDate(reply.sent_at)}
                  secondaryTypographyProps={{ color: "text.secondary", variant: "caption" }}
                />
              </ListItem>
            ))}
          </List>
        ) : (
          <Typography color="text.secondary" variant="body2">
            No replies sent yet.
          </Typography>
        )}
      </Stack>
    </Stack>
  );
}

export default LeadReplyPanel;
