import React, { useState, useEffect } from 'react';
import './App.css';
import axios from 'axios';
import { Upload, FileText, Download, BarChart3, CheckCircle, XCircle, Clock, AlertCircle, Trash2, Eye } from 'lucide-react';
import { Button } from './components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './components/ui/card';
import { Badge } from './components/ui/badge';
import { Progress } from './components/ui/progress';
import { Alert, AlertDescription } from './components/ui/alert';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './components/ui/tabs';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from './components/ui/table';
import { toast, Toaster } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

function App() {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [dragActive, setDragActive] = useState(false);
  const [selectedJob, setSelectedJob] = useState(null);

  // Fetch jobs on component mount
  useEffect(() => {
    fetchJobs();
    const interval = setInterval(fetchJobs, 3000); // Poll every 3 seconds
    return () => clearInterval(interval);
  }, []);

  const fetchJobs = async () => {
    try {
      const response = await axios.get(`${API}/jobs`);
      setJobs(response.data);
    } catch (error) {
      console.error('Error fetching jobs:', error);
    }
  };

  const handleFileSelect = (event) => {
    const file = event.target.files[0];
    if (file && file.type === 'application/pdf') {
      setSelectedFile(file);
    } else {
      toast.error('Please select a PDF file');
    }
  };

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const file = e.dataTransfer.files[0];
      if (file.type === 'application/pdf') {
        setSelectedFile(file);
      } else {
        toast.error('Please upload a PDF file');
      }
    }
  };

  const uploadFile = async () => {
    if (!selectedFile) {
      toast.error('Please select a file first');
      return;
    }

    setLoading(true);
    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
      const response = await axios.post(`${API}/upload`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      
      toast.success('File uploaded successfully! Processing started...');
      setSelectedFile(null);
      
      // Reset file input
      const fileInput = document.getElementById('file-input');
      if (fileInput) {
        fileInput.value = '';
      }
      
      fetchJobs();
    } catch (error) {
      console.error('Error uploading file:', error);
      toast.error('Error uploading file. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const downloadResult = async (jobId, format) => {
    try {
      const response = await axios.get(`${API}/download/${jobId}/${format}`, {
        responseType: 'blob',
      });
      
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `bank_statement_processed.${format}`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
      
      toast.success(`Downloaded ${format.toUpperCase()} file successfully!`);
    } catch (error) {
      console.error('Error downloading file:', error);
      toast.error('Error downloading file. Please try again.');
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="h-5 w-5 text-green-500" />;
      case 'failed':
        return <XCircle className="h-5 w-5 text-red-500" />;
      case 'processing':
        return <Clock className="h-5 w-5 text-blue-500 animate-spin" />;
      default:
        return <AlertCircle className="h-5 w-5 text-yellow-500" />;
    }
  };

  const getStatusBadge = (status) => {
    const variants = {
      completed: 'default',
      failed: 'destructive',
      processing: 'secondary',
      pending: 'outline'
    };
    
    return (
      <Badge variant={variants[status] || 'outline'} className="capitalize">
        {status}
      </Badge>
    );
  };

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      minimumFractionDigits: 2
    }).format(amount);
  };

  const JobDetails = ({ job }) => {
    if (!job || !job.result) return null;

    const { result } = job;
    const { transactions, summary, account_info } = result;

    return (
      <div className="space-y-6">
        {/* Account Information */}
        {account_info && Object.keys(account_info).length > 0 && (
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <FileText className="h-5 w-5" />
                Account Information
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {Object.entries(account_info).map(([key, value]) => (
                  <div key={key} className="space-y-1">
                    <p className="text-sm font-medium text-slate-600">
                      {key.replace('_', ' ').toUpperCase()}
                    </p>
                    <p className="text-sm">{typeof value === 'object' ? JSON.stringify(value) : value}</p>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        )}

        {/* Financial Summary */}
        {summary && (
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <BarChart3 className="h-5 w-5" />
                Financial Summary
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="text-center p-4 bg-green-50 rounded-lg">
                  <p className="text-2xl font-bold text-green-600">
                    {formatCurrency(summary.total_credits || 0)}
                  </p>
                  <p className="text-sm text-green-700">Total Credits</p>
                </div>
                <div className="text-center p-4 bg-red-50 rounded-lg">
                  <p className="text-2xl font-bold text-red-600">
                    {formatCurrency(summary.total_debits || 0)}
                  </p>
                  <p className="text-sm text-red-700">Total Debits</p>
                </div>
                <div className="text-center p-4 bg-blue-50 rounded-lg">
                  <p className="text-2xl font-bold text-blue-600">
                    {formatCurrency(summary.net_amount || 0)}
                  </p>
                  <p className="text-sm text-blue-700">Net Amount</p>
                </div>
              </div>
              
              <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <p className="font-medium">Transaction Count</p>
                  <p className="text-lg">{summary.transaction_count || 0}</p>
                </div>
                {summary.date_range && (
                  <div>
                    <p className="font-medium">Date Range</p>
                    <p className="text-sm">
                      {typeof summary.date_range === 'object' 
                        ? `${summary.date_range.start || ''} to ${summary.date_range.end || ''}` 
                        : summary.date_range}
                    </p>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        )}

        {/* Transactions Table */}
        {transactions && transactions.length > 0 && (
          <Card>
            <CardHeader>
              <CardTitle>Transactions ({transactions.length})</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Date</TableHead>
                      <TableHead>Description</TableHead>
                      <TableHead>Type</TableHead>
                      <TableHead>Amount</TableHead>
                      <TableHead>Balance</TableHead>
                      <TableHead>Category</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {transactions && transactions.length > 0 && transactions.slice(0, 50).map((txn, index) => (
                      <TableRow key={index}>
                        <TableCell className="font-mono text-sm">{txn.date || ''}</TableCell>
                        <TableCell className="max-w-xs truncate" title={txn.description || ''}>
                          {txn.description || 'N/A'}
                        </TableCell>
                        <TableCell>
                          <Badge variant={txn.txn_type === 'credit' ? 'default' : 'secondary'}>
                            {txn.txn_type || 'unknown'}
                          </Badge>
                        </TableCell>
                        <TableCell className={`font-mono ${(txn.amount || 0) >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                          {formatCurrency(Math.abs(txn.amount || 0))}
                        </TableCell>
                        <TableCell className="font-mono">
                          {formatCurrency(txn.balance || 0)}
                        </TableCell>
                        <TableCell>
                          <Badge variant="outline" className="text-xs">
                            {(txn.category || 'other').replace('_', ' ')}
                          </Badge>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
                {transactions.length > 50 && (
                  <p className="text-sm text-slate-500 mt-2 text-center">
                    Showing first 50 transactions. Download full results for complete data.
                  </p>
                )}
              </div>
            </CardContent>
          </Card>
        )}
      </div>
    );
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-indigo-100">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-slate-800 mb-2">
            Bank Statement Hub
          </h1>
          <p className="text-slate-600 text-lg">
            Advanced bank statement processing with AI-powered analysis
          </p>
        </div>

        <Tabs defaultValue="upload" className="w-full">
          <TabsList className="grid w-full grid-cols-2">
            <TabsTrigger value="upload">Upload & Process</TabsTrigger>
            <TabsTrigger value="results">Results & Downloads</TabsTrigger>
          </TabsList>

          <TabsContent value="upload" className="space-y-6">
            {/* Upload Section */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Upload className="h-5 w-5" />
                  Upload Bank Statement
                </CardTitle>
                <CardDescription>
                  Upload PDF bank statements from SBI, HDFC, ICICI, Axis Bank, or any other bank
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div
                  className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
                    dragActive
                      ? 'border-indigo-500 bg-indigo-50'
                      : 'border-slate-300 hover:border-slate-400'
                  }`}
                  onDragEnter={handleDrag}
                  onDragLeave={handleDrag}
                  onDragOver={handleDrag}
                  onDrop={handleDrop}
                >
                  <Upload className="mx-auto h-12 w-12 text-slate-400 mb-4" />
                  <div className="space-y-2">
                    <p className="text-lg font-medium">
                      {selectedFile ? selectedFile.name : 'Drop your PDF here or click to browse'}
                    </p>
                    <p className="text-sm text-slate-500">
                      Supports PDF files up to 100MB
                    </p>
                  </div>
                  
                  <input
                    id="file-input"
                    type="file"
                    accept=".pdf"
                    onChange={handleFileSelect}
                    className="hidden"
                  />
                  
                  <div className="mt-4 space-x-2">
                    <Button
                      onClick={() => document.getElementById('file-input').click()}
                      variant="outline"
                    >
                      Choose File
                    </Button>
                    
                    {selectedFile && (
                      <Button
                        onClick={uploadFile}
                        disabled={loading}
                        className="bg-indigo-600 hover:bg-indigo-700"
                      >
                        {loading ? 'Processing...' : 'Upload & Process'}
                      </Button>
                    )}
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Features */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <Card>
                <CardContent className="pt-6">
                  <div className="flex items-center space-x-2">
                    <div className="p-2 bg-green-100 rounded-full">
                      <CheckCircle className="h-5 w-5 text-green-600" />
                    </div>
                    <div>
                      <h3 className="font-semibold">Auto Bank Detection</h3>
                      <p className="text-sm text-slate-600">
                        Automatically detects bank type and format
                      </p>
                    </div>
                  </div>
                </CardContent>
              </Card>
              
              <Card>
                <CardContent className="pt-6">
                  <div className="flex items-center space-x-2">
                    <div className="p-2 bg-blue-100 rounded-full">
                      <BarChart3 className="h-5 w-5 text-blue-600" />
                    </div>
                    <div>
                      <h3 className="font-semibold">Smart Analysis</h3>
                      <p className="text-sm text-slate-600">
                        Categorizes transactions and generates insights
                      </p>
                    </div>
                  </div>
                </CardContent>
              </Card>
              
              <Card>
                <CardContent className="pt-6">
                  <div className="flex items-center space-x-2">
                    <div className="p-2 bg-purple-100 rounded-full">
                      <Download className="h-5 w-5 text-purple-600" />
                    </div>
                    <div>
                      <h3 className="font-semibold">Multiple Formats</h3>
                      <p className="text-sm text-slate-600">
                        Export to CSV, Excel, and JSON formats
                      </p>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="results" className="space-y-6">
            {/* Processing Jobs */}
            <Card>
              <CardHeader>
                <CardTitle>Processing History</CardTitle>
                <CardDescription>
                  Track your bank statement processing jobs and download results
                </CardDescription>
              </CardHeader>
              <CardContent>
                {jobs.length === 0 ? (
                  <div className="text-center py-8">
                    <FileText className="mx-auto h-12 w-12 text-slate-400 mb-4" />
                    <p className="text-slate-500">No processing jobs yet</p>
                    <p className="text-sm text-slate-400">Upload a bank statement to get started</p>
                  </div>
                ) : (
                  <div className="space-y-4">
                    {jobs.map((job) => (
                      <div key={job.id} className="border rounded-lg p-4 hover:bg-slate-50 transition-colors">
                        <div className="flex items-center justify-between">
                          <div className="flex items-center space-x-3">
                            {getStatusIcon(job.status)}
                            <div>
                              <p className="font-medium">{job.filename}</p>
                              <p className="text-sm text-slate-500">
                                Created: {new Date(job.created_at).toLocaleString()}
                              </p>
                              {job.completed_at && (
                                <p className="text-sm text-slate-500">
                                  Completed: {new Date(job.completed_at).toLocaleString()}
                                </p>
                              )}
                            </div>
                          </div>
                          
                          <div className="flex items-center space-x-2">
                            {getStatusBadge(job.status)}
                            
                            {job.status === 'completed' && (
                              <>
                                <Button
                                  size="sm"
                                  variant="outline"
                                  onClick={() => setSelectedJob(selectedJob?.id === job.id ? null : job)}
                                >
                                  <Eye className="h-4 w-4 mr-1" />
                                  View
                                </Button>
                                
                                <div className="flex space-x-1">
                                  <Button
                                    size="sm"
                                    variant="outline"
                                    onClick={() => downloadResult(job.id, 'csv')}
                                  >
                                    CSV
                                  </Button>
                                  <Button
                                    size="sm"
                                    variant="outline"
                                    onClick={() => downloadResult(job.id, 'excel')}
                                  >
                                    Excel
                                  </Button>
                                  <Button
                                    size="sm"
                                    variant="outline"
                                    onClick={() => downloadResult(job.id, 'json')}
                                  >
                                    JSON
                                  </Button>
                                </div>
                              </>
                            )}
                            
                            {job.status === 'failed' && job.error_message && (
                              <Alert className="max-w-md">
                                <AlertCircle className="h-4 w-4" />
                                <AlertDescription className="text-sm">
                                  {job.error_message}
                                </AlertDescription>
                              </Alert>
                            )}
                          </div>
                        </div>
                        
                        {job.status === 'processing' && (
                          <div className="mt-3">
                            <Progress value={50} className="w-full" />
                            <p className="text-sm text-slate-500 mt-1">Processing your bank statement...</p>
                          </div>
                        )}
                        
                        {selectedJob?.id === job.id && job.status === 'completed' && (
                          <div className="mt-4 pt-4 border-t">
                            <JobDetails job={job} />
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
      <Toaster position="top-right" />
    </div>
  );
}

export default App;