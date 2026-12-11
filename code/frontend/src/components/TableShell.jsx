import { Alert, LinearProgress, Paper, Table, TableBody, TableCell, TableContainer, TableHead, TablePagination, TableRow } from '@mui/material'

export default function TableShell({ columns, list, emptyText, children }) {
  return (
    <>
      {list.error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {list.error}
        </Alert>
      )}
      <Paper variant="outlined">
        {list.loading && <LinearProgress />}
        <TableContainer>
          <Table size="small">
            <TableHead>
              <TableRow>
                {columns.map((column) => (
                  <TableCell key={column} sx={{ fontWeight: 700 }}>
                    {column}
                  </TableCell>
                ))}
              </TableRow>
            </TableHead>
            <TableBody>
              {children}
              {!list.loading && !list.error && list.items.length === 0 && (
                <TableRow>
                  <TableCell colSpan={columns.length} align="center" sx={{ py: 4, color: 'text.secondary' }}>
                    {emptyText}
                  </TableCell>
                </TableRow>
              )}
            </TableBody>
          </Table>
        </TableContainer>
        {list.total !== undefined && (
          <TablePagination
            component="div"
            count={list.total}
            page={list.page}
            rowsPerPage={list.rowsPerPage}
            rowsPerPageOptions={[10, 25, 50, 100]}
            onPageChange={(_, page) => list.setPage(page)}
            onRowsPerPageChange={(event) => list.setRowsPerPage(Number(event.target.value))}
          />
        )}
      </Paper>
    </>
  )
}
