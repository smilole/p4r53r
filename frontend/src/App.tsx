import "@fontsource/roboto/300.css";
import "@fontsource/roboto/400.css";
import "@fontsource/roboto/500.css";
import "@fontsource/roboto/700.css";

import { Alert, CircularProgress, Container, CssBaseline, Stack, ThemeProvider, createTheme } from "@mui/material";
import { useEffect, useState } from "react";

import { Lead, createLeadsSocket, fetchLeads } from "./api/leads";
import { LeadsTable } from "./components/LeadsTable";

const theme = createTheme();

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

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Container component="main" maxWidth="lg" sx={{ py: 4 }}>
        {isLoading ? (
          <Stack alignItems="center" justifyContent="center" sx={{ minHeight: 240 }}>
            <CircularProgress />
          </Stack>
        ) : error ? (
          <Alert severity="error">{error}</Alert>
        ) : (
          <LeadsTable
            leads={leads}
            onLeadUpdated={(lead) => {
              setLeads((currentLeads) => upsertLead(currentLeads, lead, false));
            }}
          />
        )}
      </Container>
    </ThemeProvider>
  );
}

export default App;
