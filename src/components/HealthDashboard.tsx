import React, { useState, useEffect } from 'react'
import {
  Card,
  CardContent,
  Grid,
  Typography,
  Box,
  CircularProgress,
  Alert as MuiAlert,
} from '@mui/material'
import { healthApi, SystemStats } from '../api'

export const HealthDashboard: React.FC = () => {
  const [stats, setStats] = useState<SystemStats | null>(null)
  const [health, setHealth] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true)
        const [healthRes, statsRes] = await Promise.all([
          healthApi.getHealth(),
          healthApi.getStats(),
        ])
        setHealth(healthRes.data)
        setStats(statsRes.data)
        setError(null)
      } catch (err: any) {
        setError(err.message || 'Failed to fetch system health')
      } finally {
        setLoading(false)
      }
    }

    fetchData()
    const interval = setInterval(fetchData, 5000) // Refresh every 5 seconds

    return () => clearInterval(interval)
  }, [])

  if (loading && !health) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', p: 3 }}>
        <CircularProgress />
      </Box>
    )
  }

  if (error) {
    return <MuiAlert severity="error">{error}</MuiAlert>
  }

  const getStatusColor = (status: string) => {
    return status === 'up' ? 'success' : status === 'starting' ? 'warning' : 'error'
  }

  return (
    <Grid container spacing={3}>
      {/* Health Status */}
      <Grid item xs={12} md={6}>
        <Card sx={{ background: health?.status === 'healthy' ? '#c8e6c9' : '#ffccbc' }}>
          <CardContent>
            <Typography color="textSecondary" gutterBottom>
              System Status
            </Typography>
            <Typography variant="h4" sx={{ fontWeight: 'bold', mb: 2 }}>
              {health?.status === 'healthy' ? '✅ Healthy' : '⚠️ Degraded'}
            </Typography>
            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
              {health?.components && Object.entries(health.components).map(([key, value]) => (
                <Box key={key} sx={{ display: 'flex', justifyContent: 'space-between' }}>
                  <Typography variant="body2" sx={{ textTransform: 'capitalize' }}>
                    {key}:
                  </Typography>
                  <Typography
                    variant="body2"
                    sx={{
                      color: value === 'up' ? 'green' : 'orange',
                      fontWeight: 'bold',
                    }}
                  >
                    {value}
                  </Typography>
                </Box>
              ))}
            </Box>
          </CardContent>
        </Card>
      </Grid>

      {/* Quick Stats */}
      <Grid item xs={12} md={6}>
        <Card>
          <CardContent>
            <Typography color="textSecondary" gutterBottom>
              Quick Statistics
            </Typography>
            <Grid container spacing={2} sx={{ mt: 1 }}>
              <Grid item xs={6}>
                <Box sx={{ textAlign: 'center', p: 2, background: '#e3f2fd', borderRadius: 1 }}>
                  <Typography variant="h4" sx={{ fontWeight: 'bold', color: '#1976d2' }}>
                    {stats?.open_incidents || 0}
                  </Typography>
                  <Typography variant="caption">Open Incidents</Typography>
                </Box>
              </Grid>
              <Grid item xs={6}>
                <Box sx={{ textAlign: 'center', p: 2, background: '#fff3e0', borderRadius: 1 }}>
                  <Typography variant="h4" sx={{ fontWeight: 'bold', color: '#f57c00' }}>
                    {stats?.total_alerts || 0}
                  </Typography>
                  <Typography variant="caption">Total Alerts</Typography>
                </Box>
              </Grid>
              <Grid item xs={6}>
                <Box sx={{ textAlign: 'center', p: 2, background: '#f3e5f5', borderRadius: 1 }}>
                  <Typography variant="h4" sx={{ fontWeight: 'bold', color: '#7b1fa2' }}>
                    {stats?.total_incidents || 0}
                  </Typography>
                  <Typography variant="caption">Total Incidents</Typography>
                </Box>
              </Grid>
              <Grid item xs={6}>
                <Box sx={{ textAlign: 'center', p: 2, background: '#e8f5e9', borderRadius: 1 }}>
                  <Typography variant="h4" sx={{ fontWeight: 'bold', color: '#388e3c' }}>
                    {stats?.avg_mttr_minutes ? `${Math.round(stats.avg_mttr_minutes)}m` : 'N/A'}
                  </Typography>
                  <Typography variant="caption">Avg MTTR</Typography>
                </Box>
              </Grid>
            </Grid>
          </CardContent>
        </Card>
      </Grid>

      {/* System Info */}
      <Grid item xs={12}>
        <Card>
          <CardContent>
            <Typography color="textSecondary" gutterBottom>
              System Information
            </Typography>
            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1, mt: 2 }}>
              <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                <Typography variant="body2">Backend URL:</Typography>
                <Typography variant="body2" sx={{ color: '#1976d2', fontWeight: 'bold' }}>
                  http://localhost:8001
                </Typography>
              </Box>
              <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                <Typography variant="body2">API Version:</Typography>
                <Typography variant="body2" sx={{ color: '#1976d2', fontWeight: 'bold' }}>
                  {health?.version || 'N/A'}
                </Typography>
              </Box>
              <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                <Typography variant="body2">Last Updated:</Typography>
                <Typography variant="body2" sx={{ color: '#1976d2', fontWeight: 'bold' }}>
                  {health?.timestamp ? new Date(health.timestamp).toLocaleTimeString() : 'N/A'}
                </Typography>
              </Box>
            </Box>
          </CardContent>
        </Card>
      </Grid>
    </Grid>
  )
}
