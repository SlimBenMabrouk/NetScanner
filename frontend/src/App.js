import React, { useState, useEffect } from 'react';
import {
  Container,
  AppBar,
  Toolbar,
  Typography,
  Box,
  Paper,
  TextField,
  Button,
  Grid,
  Card,
  CardContent,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  CircularProgress,
  Alert
} from '@mui/material';
import { Search, Security, Speed } from '@mui/icons-material';
import axios from 'axios';

function App() {
  const [target, setTarget] = useState('');
  const [scanType, setScanType] = useState('syn');
  const [ports, setPorts] = useState('1-1000');
  const [scanning, setScanning] = useState(false);
  const [currentScan, setCurrentScan] = useState(null);
  const [results, setResults] = useState(null);
  const [scans, setScans] = useState([]);
  const [error, setError] = useState('');

  const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

  useEffect(() => {
    loadScans();
    const interval = setInterval(loadScans, 5000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    if (currentScan && currentScan.status === 'running') {
      const interval = setInterval(() => checkScanStatus(currentScan.scan_id), 2000);
      return () => clearInterval(interval);
    }
  }, [currentScan]);

  const loadScans = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/scans`);
      setScans(response.data.scans);
    } catch (err) {
      console.error('Error loading scans:', err);
    }
  };

  const startScan = async () => {
    if (!target) {
      setError('Please enter a target');
      return;
    }

    setScanning(true);
    setError('');
    setResults(null);

    try {
      const response = await axios.post(`${API_URL}/api/scan`, {
        target,
        scan_type: scanType,
        ports,
        version_detect: true,
        os_detect: true
      });

      setCurrentScan(response.data);
    } catch (err) {
      setError(err.response?.data?.error || 'Scan failed');
      setScanning(false);
    }
  };

  const checkScanStatus = async (scanId) => {
    try {
      const response = await axios.get(`${API_URL}/api/scan/${scanId}`);
      const scan = response.data;

      setCurrentScan(scan);

      if (scan.status === 'completed') {
        setResults(scan.results);
        setScanning(false);
      } else if (scan.status === 'failed') {
        setError(scan.error || 'Scan failed');
        setScanning(false);
      }
    } catch (err) {
      console.error('Error checking scan status:', err);
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'completed': return 'success';
      case 'running': return 'primary';
      case 'failed': return 'error';
      default: return 'default';
    }
  };

  return (
    <Box sx={{ flexGrow: 1 }}>
      <AppBar position="static">
        <Toolbar>
          <Security sx={{ mr: 2 }} />
          <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
            NetScanner Dashboard
          </Typography>
        </Toolbar>
      </AppBar>

      <Container maxWidth="xl" sx={{ mt: 4 }}>
        {/* Scan Form */}
        <Paper sx={{ p: 3, mb: 3 }}>
          <Typography variant="h5" gutterBottom>
            New Scan
          </Typography>
          
          <Grid container spacing={2}>
            <Grid item xs={12} md={4}>
              <TextField
                fullWidth
                label="Target (IP/Domain/CIDR)"
                value={target}
                onChange={(e) => setTarget(e.target.value)}
                placeholder="192.168.1.1 or example.com"
              />
            </Grid>
            <Grid item xs={12} md={3}>
              <TextField
                fullWidth
                label="Ports"
                value={ports}
                onChange={(e) => setPorts(e.target.value)}
                placeholder="1-1000 or 22,80,443"
              />
            </Grid>
            <Grid item xs={12} md={3}>
              <TextField
                fullWidth
                select
                label="Scan Type"
                value={scanType}
                onChange={(e) => setScanType(e.target.value)}
                SelectProps={{ native: true }}
              >
                <option value="syn">TCP SYN (Stealth)</option>
                <option value="connect">TCP Connect</option>
                <option value="udp">UDP</option>
              </TextField>
            </Grid>
            <Grid item xs={12} md={2}>
              <Button
                fullWidth
                variant="contained"
                size="large"
                onClick={startScan}
                disabled={scanning}
                startIcon={scanning ? <CircularProgress size={20} /> : <Search />}
              >
                {scanning ? 'Scanning...' : 'Scan'}
              </Button>
            </Grid>
          </Grid>

          {error && (
            <Alert severity="error" sx={{ mt: 2 }}>
              {error}
            </Alert>
          )}
        </Paper>

        {/* Current Scan Status */}
        {currentScan && (
          <Paper sx={{ p: 3, mb: 3 }}>
            <Typography variant="h6" gutterBottom>
              Scan Status
            </Typography>
            <Grid container spacing={2}>
              <Grid item xs={12} md={3}>
                <Card>
                  <CardContent>
                    <Typography color="textSecondary" gutterBottom>
                      Status
                    </Typography>
                    <Chip
                      label={currentScan.status.toUpperCase()}
                      color={getStatusColor(currentScan.status)}
                    />
                  </CardContent>
                </Card>
              </Grid>
              <Grid item xs={12} md={3}>
                <Card>
                  <CardContent>
                    <Typography color="textSecondary" gutterBottom>
                      Targets
                    </Typography>
                    <Typography variant="h5">
                      {currentScan.targets}
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
              <Grid item xs={12} md={3}>
                <Card>
                  <CardContent>
                    <Typography color="textSecondary" gutterBottom>
                      Duration
                    </Typography>
                    <Typography variant="h5">
                      {currentScan.duration ? `${currentScan.duration.toFixed(1)}s` : '-'}
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
            </Grid>
          </Paper>
        )}

        {/* Results */}
        {results && results.length > 0 && (
          <Paper sx={{ p: 3, mb: 3 }}>
            <Typography variant="h6" gutterBottom>
              Scan Results
            </Typography>
            
            {results.map((host, idx) => (
              <Box key={idx} sx={{ mb: 3 }}>
                <Typography variant="subtitle1" gutterBottom>
                  <strong>Host:</strong> {host.ip} {host.hostname && `(${host.hostname})`}
                </Typography>
                
                {host.os_info && host.os_info.os !== 'unknown' && (
                  <Typography variant="body2" gutterBottom>
                    <strong>OS:</strong> {host.os_info.os} ({host.os_info.confidence}% confidence)
                  </Typography>
                )}

                {host.ports && host.ports.length > 0 && (
                  <TableContainer>
                    <Table size="small">
                      <TableHead>
                        <TableRow>
                          <TableCell>Port</TableCell>
                          <TableCell>Protocol</TableCell>
                          <TableCell>State</TableCell>
                          <TableCell>Service</TableCell>
                          <TableCell>Version</TableCell>
                        </TableRow>
                      </TableHead>
                      <TableBody>
                        {host.ports.map((port, pidx) => (
                          <TableRow key={pidx}>
                            <TableCell>{port.port}</TableCell>
                            <TableCell>{port.protocol}</TableCell>
                            <TableCell>
                              <Chip
                                label={port.state}
                                color={port.state === 'open' ? 'success' : 'default'}
                                size="small"
                              />
                            </TableCell>
                            <TableCell>{port.service}</TableCell>
                            <TableCell>{port.version || '-'}</TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  </TableContainer>
                )}
              </Box>
            ))}
          </Paper>
        )}

        {/* Recent Scans */}
        <Paper sx={{ p: 3 }}>
          <Typography variant="h6" gutterBottom>
            Recent Scans
          </Typography>
          <TableContainer>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>Scan ID</TableCell>
                  <TableCell>Status</TableCell>
                  <TableCell>Targets</TableCell>
                  <TableCell>Start Time</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {scans.map((scan) => (
                  <TableRow key={scan.scan_id}>
                    <TableCell>{scan.scan_id.substring(0, 8)}...</TableCell>
                    <TableCell>
                      <Chip
                        label={scan.status}
                        color={getStatusColor(scan.status)}
                        size="small"
                      />
                    </TableCell>
                    <TableCell>{scan.targets}</TableCell>
                    <TableCell>{new Date(scan.start_time).toLocaleString()}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </Paper>
      </Container>
    </Box>
  );
}

export default App;
