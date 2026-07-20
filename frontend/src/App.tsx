import "@fontsource/roboto/300.css";
import "@fontsource/roboto/400.css";
import "@fontsource/roboto/500.css";
import "@fontsource/roboto/700.css";

import {
  Alert,
  CircularProgress,
  Container,
  CssBaseline,
  Stack,
  Tab,
  Tabs,
  ThemeProvider,
  createTheme,
} from "@mui/material";
import { SyntheticEvent, useEffect, useState } from "react";

import { Lead, createLeadsSocket, fetchLeads } from "./api/leads";
import { LeadsTable } from "./components/LeadsTable";
import { ReplyTemplatesManager } from "./components/ReplyTemplatesManager";
import { SettingsPanel } from "./components/SettingsPanel";

const theme = createTheme();

type ActiveTab = "leads" | "reply-templates" | "settings";

function upsertLead(existingLeads: Lead[], lead: Lead, prepend: boolean): Lead[] {
  const existingIndex = existingLeads.findIndex((item) => item.id === lead.id);

  if (existingIndex === -1) {
    return prepend ? [lead, ...existingLeads] : [...existingLeads, lead];
  }

  const nextLeads = [...existingLeads];
  nextLeads[existingIndex] = lead;
  return nextLeads;
}

export function App() {
  const [activeTab, setActiveTab] = useState<ActiveTab>("leads");
  const [leads, setLeads] = useState<Lead[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const socket = createLeadsSocket((lead) => {
      setLeads((currentLeads) => upsertLead(currentLeads, lead, true));
    });

    void (async () => {
      try {
        setIsLoading(true);
        setError(null);
        const initialLeads = await fetchLeads();
        setLeads(initialLeads);
      } catch (fetchError) {
        const message = fetchError instanceof Error ? fetchError.message : "Failed to load leads";
        setError(message);
      } finally {
        setIsLoading(false);
      }
    })();

    return () => {
      socket.close();
    };
  }, []);

  const handleTabChange = (_event: SyntheticEvent, value: ActiveTab) => {
    setActiveTab(value);
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Container component="main" maxWidth="lg" sx={{ py: 4 }}>
        <Tabs onChange={handleTabChange} sx={{ mb: 3 }} value={activeTab}>
          <Tab label="Leads" value="leads" />
          <Tab label="Reply Templates" value="reply-templates" />
          <Tab label="Settings" value="settings" />
        </Tabs>

        {activeTab === "leads" ? (
          isLoading ? (
            <Stack alignItems="center" justifyContent="center" sx={{ minHeight: 240 }}>
              <CircularProgress />
            </Stack>
          ) : error ? (
            <Alert severity="error">{error}</Alert>
          ) : (
            <LeadsTable
              leads={leads}
              onLeadDeleted={(id) => {
                setLeads((currentLeads) => currentLeads.filter((lead) => lead.id !== id));
              }}
              onLeadUpdated={(lead) => {
                setLeads((currentLeads) => upsertLead(currentLeads, lead, false));
              }}
            />
          )
        ) : activeTab === "reply-templates" ? (
          <ReplyTemplatesManager />
        ) : (
          <SettingsPanel />
        )}
      </Container>
    </ThemeProvider>
  );
}

export default App;