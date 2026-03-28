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
  Button,
} from '@mui/material'
import { incidentsApi, Incident } from '../api'

export const IncidentsList: React.FC = () => {
  const [incidents, setIncidents] = useState<Incident[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetchIncidents = async () => {
    try {
      setLoading(true)
      const response = await incidentsApi.getIncidents(1, 50)
      setIncidents(response.data.items)
      setError(null)
    } catch (err: any) {
      setError(err.message || 'Failed to fetch incidents')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchIncidents()
  }, [])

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
      case 'OPEN':
        return 'error'
      case 'IN_PROGRESS':
        return 'warning'
      case 'RESOLVED':
        return 'success'
      case 'CLOSED':
        return 'default'
      default:
        return 'default'
    }
  }

  if (loading && incidents.length === 0) {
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
          <span>Total Incidents: {incidents.length}</span>
          <Button variant="outlined" size="small" onClick={fetchIncidents}>
            Refresh
          </Button>
        </Box>

        {incidents.length === 0 ? (
          <MuiAlert severity="info">No incidents found</MuiAlert>
        ) : (
          <TableContainer component={Paper}>
            <Table size="small">
              <TableHead>
                <TableRow sx={{ background: '#f5f5f5' }}>
                  <TableCell><strong>Title</strong></TableCell>
                  <TableCell align="center"><strong>Severity</strong></TableCell>
                  <TableCell align="center"><strong>Status</strong></TableCell>
                  <TableCell align="center"><strong>Created</strong></TableCell>
                  <TableCell align="center"><strong>Updated</strong></TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {incidents.map((incident) => (
                  <TableRow key={incident.id} hover>
                    <TableCell>{incident.title}</TableCell>
                    <TableCell align="center">
                      <Chip
                        label={incident.severity}
                        color={getSeverityColor(incident.severity) as any}
                        size="small"
                      />
                    </TableCell>
                    <TableCell align="center">
                      <Chip
                        label={incident.status}
                        color={getStatusColor(incident.status) as any}
                        size="small"
                      />
                    </TableCell>
                    <TableCell align="center">
                      <span style={{ fontSize: '0.85rem' }}>
                        {new Date(incident.created_at).toLocaleString()}
                      </span>
                    </TableCell>
                    <TableCell align="center">
                      <span style={{ fontSize: '0.85rem' }}>
                        {new Date(incident.updated_at).toLocaleString()}
                      </span>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        )}
      </CardContent>
    </Card>
  )
}
