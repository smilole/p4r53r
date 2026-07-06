import "@fontsource/roboto/300.css";
import "@fontsource/roboto/400.css";
import "@fontsource/roboto/500.css";
import "@fontsource/roboto/700.css";

import { Container, CssBaseline, ThemeProvider, Typography, createTheme } from "@mui/material";

const theme = createTheme();

export function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Container component="main" maxWidth="lg" sx={{ py: 4 }}>
        <Typography component="h1" variant="h5">
          Telegram Leads CRM
        </Typography>
      </Container>
    </ThemeProvider>
  );
}

export default App;
