import DeleteIcon from "@mui/icons-material/Delete";
import ExpandMoreIcon from "@mui/icons-material/ExpandMore";
import {
  Alert,
  Chip,
  Collapse,
  FormControl,
  IconButton,
  InputLabel,
  MenuItem,
  Paper,
  Select,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Typography,
} from "@mui/material";
import { Fragment, MouseEvent, useMemo, useState } from "react";

import { Lead, LeadStatus, deleteLead, updateLeadStatus } from "../api/leads";
import ConfirmDialog from "./ConfirmDialog";
import LeadReplyPanel from "./LeadReplyPanel";

const LEAD_STATUSES: LeadStatus[] = ["NEW", "IN_PROGRESS", "ANSWERED", "CLOSED"];
const CATEGORY_FALLBACK = "Uncategorized";
const MESSAGE_PREVIEW_LENGTH = 100;

interface LeadsTableProps {
  leads: Lead[];
  onLeadUpdated: (lead: Lead) => void;
  onLeadDeleted: (id: number) => void;
}

function formatMessageDate(value: string): string {
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

function truncateMessage(text: string): string {
  if (text.length <= MESSAGE_PREVIEW_LENGTH) {
    return text;
  }

  return `${text.slice(0, MESSAGE_PREVIEW_LENGTH).trimEnd()}...`;
}

function categoryColor(category: string | null): "default" | "primary" | "secondary" | "success" | "warning" | "error" {
  if (!category) {
    return "default";
  }

  const normalized = category.toLowerCase();

  if (normalized.includes("hot") || normalized.includes("high")) {
    return "error";
  }

  if (normalized.includes("warm") || normalized.includes("medium")) {
    return "warning";
  }

  if (normalized.includes("cold") || normalized.includes("low")) {
    return "default";
  }

  return "primary";
}

export function LeadsTable({ leads, onLeadUpdated, onLeadDeleted }: LeadsTableProps) {
  const [updatingId, setUpdatingId] = useState<number | null>(null);
  const [updateError, setUpdateError] = useState<string | null>(null);
  const [expandedLeadIds, setExpandedLeadIds] = useState<number[]>([]);
  const [deleteTargetId, setDeleteTargetId] = useState<number | null>(null);
  const [deleteLoading, setDeleteLoading] = useState(false);
  const [deleteError, setDeleteError] = useState<string | null>(null);

  const rows = useMemo(() => leads, [leads]);

  const handleStatusChange = async (id: number, status: LeadStatus) => {
    setUpdatingId(id);
    setUpdateError(null);

    try {
      const updatedLead = await updateLeadStatus(id, status);
      onLeadUpdated(updatedLead);
    } catch (error) {
      const message = error instanceof Error ? error.message : "Failed to update lead status";
      setUpdateError(message);
    } finally {
      setUpdatingId(null);
    }
  };

  const handleToggleExpanded = (leadId: number) => {
    setExpandedLeadIds((currentIds) =>
      currentIds.includes(leadId) ? currentIds.filter((id) => id !== leadId) : [...currentIds, leadId],
    );
  };

  const handleRowClick = (leadId: number) => {
    handleToggleExpanded(leadId);
  };

  const handleToggleButtonClick = (event: MouseEvent<HTMLButtonElement>, leadId: number) => {
    event.stopPropagation();
    handleToggleExpanded(leadId);
  };

  const handleDeleteButtonClick = (event: MouseEvent<HTMLButtonElement>, leadId: number) => {
    event.stopPropagation();
    setDeleteError(null);
    setDeleteTargetId(leadId);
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
      await deleteLead(deleteTargetId);
      onLeadDeleted(deleteTargetId);
      setDeleteTargetId(null);
    } catch (error) {
      const message = error instanceof Error ? error.message : "Failed to delete lead";
      setDeleteError(message);
    } finally {
      setDeleteLoading(false);
    }
  };

  return (
    <Stack spacing={3}>
      <Stack spacing={1}>
        <Typography component="h1" variant="h4">
          Leads
        </Typography>
        <Typography color="text.secondary" variant="body1">
          Live list of incoming Telegram leads.
        </Typography>
      </Stack>

      {updateError ? <Alert severity="error">{updateError}</Alert> : null}
      {deleteError ? <Alert severity="error">{deleteError}</Alert> : null}

      <TableContainer component={Paper} variant="outlined">
        <Table sx={{ minWidth: 1020 }}>
          <TableHead>
            <TableRow>
              <TableCell padding="checkbox" />
              <TableCell>Date</TableCell>
              <TableCell>Chat</TableCell>
              <TableCell>Message</TableCell>
              <TableCell align="right">Score</TableCell>
              <TableCell>Category</TableCell>
              <TableCell>Status</TableCell>
              <TableCell padding="checkbox" />
            </TableRow>
          </TableHead>
          <TableBody>
            {rows.map((lead) => {
              const isExpanded = expandedLeadIds.includes(lead.id);

              return (
                <Fragment key={lead.id}>
                  <TableRow
                    hover
                    onClick={() => handleRowClick(lead.id)}
                    sx={{ "& > *": { borderBottom: isExpanded ? 0 : undefined }, cursor: "pointer" }}
                  >
                    <TableCell padding="checkbox">
                      <IconButton
                        aria-label={isExpanded ? "Collapse replies" : "Expand replies"}
                        onClick={(event) => handleToggleButtonClick(event, lead.id)}
                        size="small"
                      >
                        <ExpandMoreIcon
                          sx={{
                            transform: isExpanded ? "rotate(180deg)" : "rotate(0deg)",
                            transition: (theme) => theme.transitions.create("transform", {
                              duration: theme.transitions.duration.shortest,
                            }),
                          }}
                        />
                      </IconButton>
                    </TableCell>
                    <TableCell sx={{ whiteSpace: "nowrap" }}>{formatMessageDate(lead.telegram_message.message_date)}</TableCell>
                    <TableCell>{lead.telegram_message.chat.title}</TableCell>
                    <TableCell sx={{ maxWidth: 420 }}>
                      <Typography title={lead.telegram_message.text} variant="body2">
                        {truncateMessage(lead.telegram_message.text)}
                      </Typography>
                    </TableCell>
                    <TableCell align="right">{lead.score}</TableCell>
                    <TableCell>
                      <Chip
                        color={categoryColor(lead.category)}
                        label={lead.category ?? CATEGORY_FALLBACK}
                        size="small"
                        variant={lead.category ? "filled" : "outlined"}
                      />
                    </TableCell>
                    <TableCell
                      onClick={(event) => {
                        event.stopPropagation();
                      }}
                      sx={{ minWidth: 180 }}
                    >
                      <FormControl fullWidth size="small">
                        <InputLabel id={`lead-status-label-${lead.id}`}>Status</InputLabel>
                        <Select
                          disabled={updatingId === lead.id}
                          label="Status"
                          labelId={`lead-status-label-${lead.id}`}
                          value={lead.status}
                          onChange={(event) => handleStatusChange(lead.id, event.target.value as LeadStatus)}
                        >
                          {LEAD_STATUSES.map((status) => (
                            <MenuItem key={status} value={status}>
                              {status}
                            </MenuItem>
                          ))}
                        </Select>
                      </FormControl>
                    </TableCell>
                    <TableCell padding="checkbox">
                      <IconButton
                        aria-label="Delete lead"
                        color="error"
                        onClick={(event) => handleDeleteButtonClick(event, lead.id)}
                        size="small"
                      >
                        <DeleteIcon />
                      </IconButton>
                    </TableCell>
                  </TableRow>
                  <TableRow>
                    <TableCell colSpan={8} sx={{ borderBottom: isExpanded ? undefined : 0, p: 0 }}>
                      <Collapse in={isExpanded} mountOnEnter timeout="auto" unmountOnExit>
                        <LeadReplyPanel leadId={lead.id} />
                      </Collapse>
                    </TableCell>
                  </TableRow>
                </Fragment>
              );
            })}
            {rows.length === 0 ? (
              <TableRow>
                <TableCell colSpan={8}>
                  <Typography align="center" color="text.secondary" sx={{ py: 4 }} variant="body2">
                    No leads yet.
                  </Typography>
                </TableCell>
              </TableRow>
            ) : null}
          </TableBody>
        </Table>
      </TableContainer>

      <ConfirmDialog
        description="Это действие необратимо. Лид и связанные с ним данные будут удалены."
        loading={deleteLoading}
        onCancel={handleCancelDelete}
        onConfirm={() => void handleConfirmDelete()}
        open={deleteTargetId !== null}
        title="Удалить лид?"
      />
    </Stack>
  );
}

export default LeadsTable;