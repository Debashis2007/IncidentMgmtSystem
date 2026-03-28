import React, { useState, useEffect } from 'react'
import {
  Card,
  CardContent,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Chip,
  CircularProgress,
  Box,
  Alert as MuiAlert,
  Pagination,
  Button,
} from '@mui/material'
import { alertsApi, Alert } from '../api'

export const AlertsList: React.FC = () => {
  const [alerts, setAlerts] = useState<Alert[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [page, setPage] = useState(1)
  const [total, setTotal] = useState(0)
  const perPage = 10

  const fetchAlerts = async () => {
    try {
      setLoading(true)
      const response = await alertsApi.getAlerts(page, perPage)
      setAlerts(response.data.items)
      setTotal(response.data.total)
      setError(null)
    } catch (err: any) {
      setError(err.message || 'Failed to fetch alerts')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchAlerts()
  }, [page])

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'CRITICAL':
        return 'error'
      case 'HIGH':
        return 'warning'
      case 'MEDIUM':
        return 'info'
      case 'LOW':
        return 'success'
      default:
        return 'default'
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'NEW':
        return 'primary'
      case 'ACKNOWLEDGED':
        return 'warning'
      case 'RESOLVED':
        return 'success'
      default:
        return 'default'
    }
  }

  if (loading && alerts.length === 0) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', p: 3 }}>
        <CircularProgress />
      </Box>
    )
  }

  if (error) {
    return <MuiAlert severity="error">{error}</MuiAlert>
  }

  return (
    <Card>
      <CardContent>
        <Box sx={{ mb: 2, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <span>Total Alerts: {total}</span>
          <Button variant="outlined" size="small" onClick={fetchAlerts}>
            Refresh
          </Button>
        </Box>

        {alerts.length === 0 ? (
          <MuiAlert severity="info">No alerts found</MuiAlert>
        ) : (
          <>
            <TableContainer component={Paper}>
              <Table size="small">
                <TableHead>
                  <TableRow sx={{ background: '#f5f5f5' }}>
                    <TableCell><strong>Source</strong></TableCell>
                    <TableCell><strong>Title</strong></TableCell>
                    <TableCell align="center"><strong>Severity</strong></TableCell>
                    <TableCell align="center"><strong>Status</strong></TableCell>
                    <TableCell align="center"><strong>Created</strong></TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {alerts.map((alert) => (
                    <TableRow key={alert.id} hover>
                      <TableCell>
                        <Chip label={alert.source} size="small" variant="outlined" />
                      </TableCell>
                      <TableCell>{alert.title}</TableCell>
                      <TableCell align="center">
                        <Chip
                          label={alert.severity}
                          color={getSeverityColor(alert.severity) as any}
                          size="small"
                        />
                      </TableCell>
                      <TableCell align="center">
                        <Chip
                          label={alert.status}
                          color={getStatusColor(alert.status) as any}
                          size="small"
                        />
                      </TableCell>
                      <TableCell align="center">
                        <span style={{ fontSize: '0.85rem' }}>
                          {new Date(alert.created_at).toLocaleString()}
                        </span>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>

            {total > perPage && (
              <Box sx={{ display: 'flex', justifyContent: 'center', mt: 2 }}>
                <Pagination
                  count={Math.ceil(total / perPage)}
                  page={page}
                  onChange={(e, value) => setPage(value)}
                />
              </Box>
            )}
          </>
        )}
      </CardContent>
    </Card>
  )
}
