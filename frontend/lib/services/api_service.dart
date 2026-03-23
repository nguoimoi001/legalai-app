import 'dart:convert';
import 'dart:typed_data';
import 'package:http/http.dart' as http;
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../core/config/api_config.dart';

// Provider for ApiService
final apiServiceProvider = Provider<ApiService>((ref) {
  return apiService;
});

class ApiService {
  final String baseUrl = ApiConfig.baseUrl;
  String? _token;

  // Set auth token
  void setToken(String token) {
    _token = token;
  }

  // Clear auth token
  void clearToken() {
    _token = null;
  }

  // Get headers
  Map<String, String> _getHeaders({bool includeAuth = true}) {
    final headers = {
      'Content-Type': 'application/json',
    };
    
    if (includeAuth && _token != null) {
      headers['Authorization'] = 'Bearer $_token';
    }
    
    return headers;
  }

  // Handle response
  dynamic _handleResponse(http.Response response) {
    if (response.statusCode >= 200 && response.statusCode < 300) {
      if (response.body.isEmpty) return null;
      return json.decode(response.body);
    } else {
      final error = json.decode(response.body);
      throw Exception(error['detail'] ?? 'Request failed');
    }
  }

  // GET request
  Future<dynamic> get(String endpoint, {bool includeAuth = true}) async {
    try {
      final response = await http.get(
        Uri.parse('$baseUrl$endpoint'),
        headers: _getHeaders(includeAuth: includeAuth),
      ).timeout(ApiConfig.receiveTimeout);
      
      return _handleResponse(response);
    } catch (e) {
      throw Exception('Network error: $e');
    }
  }

  // POST request
  Future<dynamic> post(String endpoint, {Map<String, dynamic>? body, bool includeAuth = true}) async {
    try {
      final response = await http.post(
        Uri.parse('$baseUrl$endpoint'),
        headers: _getHeaders(includeAuth: includeAuth),
        body: body != null ? json.encode(body) : null,
      ).timeout(ApiConfig.receiveTimeout);
      
      return _handleResponse(response);
    } catch (e) {
      throw Exception('Network error: $e');
    }
  }

  // PUT request
  Future<dynamic> put(String endpoint, {Map<String, dynamic>? body, bool includeAuth = true}) async {
    try {
      final response = await http.put(
        Uri.parse('$baseUrl$endpoint'),
        headers: _getHeaders(includeAuth: includeAuth),
        body: body != null ? json.encode(body) : null,
      ).timeout(ApiConfig.receiveTimeout);
      
      return _handleResponse(response);
    } catch (e) {
      throw Exception('Network error: $e');
    }
  }

  // DELETE request
  Future<dynamic> delete(String endpoint, {bool includeAuth = true}) async {
    try {
      final response = await http.delete(
        Uri.parse('$baseUrl$endpoint'),
        headers: _getHeaders(includeAuth: includeAuth),
      ).timeout(ApiConfig.receiveTimeout);
      
      return _handleResponse(response);
    } catch (e) {
      throw Exception('Network error: $e');
    }
  }

  // Health check
  Future<bool> healthCheck() async {
    try {
      final response = await get(ApiConfig.healthEndpoint, includeAuth: false);
      return response['status'] == 'healthy';
    } catch (e) {
      return false;
    }
  }

  // Dashboard APIs
  Future<Map<String, dynamic>> getDashboardStats() async {
    return await get('/api/dashboard/stats');
  }

  Future<List<dynamic>> getRecentContracts({int limit = 5}) async {
    return await get('/api/dashboard/recent-contracts?limit=$limit');
  }

  // Contract APIs
  Future<List<dynamic>> getContracts({int skip = 0, int limit = 20}) async {
    return await get('/api/contracts?skip=$skip&limit=$limit');
  }

  Future<Map<String, dynamic>> deleteContract(String contractId) async {
    return await delete('/api/contracts/$contractId');
  }

  Future<Map<String, dynamic>> getContract(String id) async {
    return await get('/api/contracts/$id');
  }

  Future<List<dynamic>> getContractClauses(String contractId) async {
    return await get('/api/contracts/$contractId/clauses');
  }

  // User APIs
  Future<Map<String, dynamic>> getCurrentUser() async {
    return await get('/api/auth/me');
  }

  Future<List<dynamic>> getUsers({int skip = 0, int limit = 100}) async {
    return await get('/api/users?skip=$skip&limit=$limit');
  }

  // Legal Rules APIs
  Future<List<dynamic>> getLegalRules({int skip = 0, int limit = 100}) async {
    return await get('/api/legal-rules?skip=$skip&limit=$limit');
  }
  
  // Contract Upload & Analysis
  Future<Map<String, dynamic>> uploadContract(Uint8List fileBytes, String fileName) async {
    try {
      var request = http.MultipartRequest(
        'POST',
        Uri.parse('$baseUrl/api/contracts/upload'),
      );
      
      // Add auth header
      if (_token != null) {
        request.headers['Authorization'] = 'Bearer $_token';
      }
      
      // Add file from bytes (works on web)
      request.files.add(http.MultipartFile.fromBytes(
        'file',
        fileBytes,
        filename: fileName,
      ));
      
      // Use longer timeout for upload and AI analysis (15 minutes)
      var streamedResponse = await request.send().timeout(ApiConfig.uploadTimeout);
      var response = await http.Response.fromStream(streamedResponse);
      
      return _handleResponse(response);
    } catch (e) {
      throw Exception('Network error: $e');
    }
  }
  
  // Get contract processing status - dùng để polling
  Future<Map<String, dynamic>> getContractStatus(String contractId) async {
    return await get('/api/contracts/$contractId/status');
  }
  
  // Get contract progress - optimized for polling
  Future<Map<String, dynamic>> getContractProgress(String contractId) async {
    return await get('/api/contracts/$contractId/progress');
  }
  
  // Get contracts currently being processed by current user
  Future<Map<String, dynamic>> getProcessingContracts() async {
    return await get('/api/contracts/processing');
  }
  
  // Check AI health
  Future<Map<String, dynamic>> checkAIHealth() async {
    return await get('/api/ai/health', includeAuth: false);
  }
  
  // Upload file to endpoint
  Future<Map<String, dynamic>> uploadFile(String endpoint, Uint8List fileBytes, String fileName) async {
    try {
      var request = http.MultipartRequest(
        'POST',
        Uri.parse('$baseUrl$endpoint'),
      );
      
      if (_token != null) {
        request.headers['Authorization'] = 'Bearer $_token';
      }
      
      request.files.add(http.MultipartFile.fromBytes(
        'file',
        fileBytes,
        filename: fileName,
      ));
      
      var streamedResponse = await request.send().timeout(ApiConfig.uploadTimeout);
      var response = await http.Response.fromStream(streamedResponse);
      
      return _handleResponse(response);
    } catch (e) {
      throw Exception('Upload error: $e');
    }
  }
  
  // POST form data
  Future<Map<String, dynamic>> postForm(String endpoint, Map<String, dynamic> formData) async {
    try {
      var request = http.MultipartRequest(
        'POST',
        Uri.parse('$baseUrl$endpoint'),
      );
      
      if (_token != null) {
        request.headers['Authorization'] = 'Bearer $_token';
      }
      
      // Add form fields
      formData.forEach((key, value) {
        if (value != null) {
          request.fields[key] = value.toString();
        }
      });
      
      var streamedResponse = await request.send().timeout(ApiConfig.receiveTimeout);
      var response = await http.Response.fromStream(streamedResponse);
      
      return _handleResponse(response);
    } catch (e) {
      throw Exception('Form submit error: $e');
    }
  }
  
  // ==================== LEGAL DOCUMENTS MANAGEMENT ====================
  
  // Get list of legal documents
  Future<Map<String, dynamic>> getLegalDocuments() async {
    return await get('/api/admin/legal-docs');
  }
  
  // Get single legal document details
  Future<Map<String, dynamic>> getLegalDocument(String docId) async {
    return await get('/api/admin/legal-docs/$docId');
  }
  
  // Upload legal document
  Future<Map<String, dynamic>> uploadLegalDocument(
    Uint8List fileBytes,
    String fileName,
    {String description = ''}
  ) async {
    try {
      var request = http.MultipartRequest(
        'POST',
        Uri.parse('$baseUrl/api/admin/legal-docs/upload'),
      );
      
      if (_token != null) {
        request.headers['Authorization'] = 'Bearer $_token';
      }
      
      // Add file
      request.files.add(http.MultipartFile.fromBytes(
        'file',
        fileBytes,
        filename: fileName,
      ));
      
      // Add description
      if (description.isNotEmpty) {
        request.fields['description'] = description;
      }
      
      var streamedResponse = await request.send().timeout(ApiConfig.uploadTimeout);
      var response = await http.Response.fromStream(streamedResponse);
      
      return _handleResponse(response);
    } catch (e) {
      throw Exception('Upload error: $e');
    }
  }
  
  // Delete legal document
  Future<Map<String, dynamic>> deleteLegalDocument(String docId) async {
    return await delete('/api/admin/legal-docs/$docId');
  }
  
  // Trigger VectorStore re-indexing
  Future<Map<String, dynamic>> reindexVectorStore() async {
    return await post('/api/admin/legal-docs/reindex');
  }
  
  // Get re-index progress
  Future<Map<String, dynamic>> getReindexProgress(String taskId) async {
    return await get('/api/admin/legal-docs/reindex/progress/$taskId');
  }
  
  // Get VectorStore status
  Future<Map<String, dynamic>> getVectorStoreStatus() async {
    return await get('/api/admin/legal-docs/vectorstore-status');
  }
  
  // Ensure VectorStore exists (auto-create if missing)
  Future<Map<String, dynamic>> ensureVectorStore() async {
    return await post('/api/admin/legal-docs/ensure-vectorstore');
  }
  
  // Get audit logs with filters
  Future<Map<String, dynamic>> getAuditLogs({
    int skip = 0,
    int limit = 50,
    String? userId,
    String? action,
    String? resourceType,
    String? startDate,
    String? endDate,
  }) async {
    final params = <String, String>{
      'skip': skip.toString(),
      'limit': limit.toString(),
    };
    
    if (userId != null) params['user_id'] = userId;
    if (action != null) params['action'] = action;
    if (resourceType != null) params['resource_type'] = resourceType;
    if (startDate != null) params['start_date'] = startDate;
    if (endDate != null) params['end_date'] = endDate;
    
    final queryString = params.entries
        .map((e) => '${e.key}=${Uri.encodeComponent(e.value)}')
        .join('&');
    
    return await get('/api/admin/audit-logs?$queryString');
  }
  
  // ==================== ADMIN DASHBOARD ====================
  
  // Get admin dashboard statistics
  Future<Map<String, dynamic>> getAdminDashboardStats() async {
    return await get('/api/admin/stats/dashboard');
  }
  
  // Get system health status
  Future<Map<String, dynamic>> getSystemHealth() async {
    return await get('/api/admin/system/health');
  }
  
  // ==================== PDPD COMPLIANCE ====================
  
  // Delete own account (user self-delete)
  Future<Map<String, dynamic>> deleteOwnAccount({
    required String password,
    required bool deleteContracts,
  }) async {
    return await postForm('/api/auth/delete-account', {
      'password': password,
      'delete_contracts': deleteContracts,
    });
  }
  
  // Delete user by admin
  Future<Map<String, dynamic>> deleteUserByAdmin({
    required String userId,
    required bool deleteContracts,
    String reason = '',
  }) async {
    final queryParams = 'delete_contracts=$deleteContracts&reason=${Uri.encodeComponent(reason)}';
    return await delete('/api/admin/users/$userId?$queryParams');
  }
  
  // ==================== PARALLEL PROCESSING MODE ====================
  
  // Get parallel processing mode
  Future<Map<String, dynamic>> getParallelMode() async {
    return await get('/api/admin/system/parallel-mode');
  }
  
  // Update parallel processing mode
  Future<Map<String, dynamic>> updateParallelMode(String mode) async {
    return await post('/api/admin/system/parallel-mode?mode=$mode', body: {});
  }
  
  // ==================== FILE DOWNLOAD ====================
  
  // Download binary file (for PDF/Excel exports)
  Future<Uint8List?> downloadFile(String endpoint) async {
    try {
      final headers = <String, String>{};
      
      if (_token != null) {
        headers['Authorization'] = 'Bearer $_token';
      }
      
      final response = await http.get(
        Uri.parse('$baseUrl$endpoint'),
        headers: headers,
      ).timeout(ApiConfig.receiveTimeout);
      
      if (response.statusCode >= 200 && response.statusCode < 300) {
        return response.bodyBytes;
      } else {
        final error = json.decode(response.body);
        throw Exception(error['detail'] ?? 'Download failed');
      }
    } catch (e) {
      throw Exception('Download error: $e');
    }
  }
  
  // ==================== RULE MANAGEMENT ====================
  
  // Get list of rules with filters
  Future<Map<String, dynamic>> getRules({
    bool activeOnly = false,
    String? category,
    String? severity,
    String? ruleType,
    int skip = 0,
    int limit = 100,
  }) async {
    final params = <String, String>{
      'skip': skip.toString(),
      'limit': limit.toString(),
      'active_only': activeOnly.toString(),
    };
    
    if (category != null) params['category'] = category;
    if (severity != null) params['severity'] = severity;
    if (ruleType != null) params['rule_type'] = ruleType;
    
    final queryString = params.entries
        .map((e) => '${e.key}=${Uri.encodeComponent(e.value)}')
        .join('&');
    
    return await get('/api/admin/rules?$queryString');
  }
  
  // Get single rule
  Future<Map<String, dynamic>> getRule(String ruleId) async {
    return await get('/api/admin/rules/$ruleId');
  }
  
  // Create new rule
  Future<Map<String, dynamic>> createRule(Map<String, dynamic> ruleData) async {
    return await post('/api/admin/rules', body: ruleData);
  }
  
  // Update rule
  Future<Map<String, dynamic>> updateRule(String ruleId, Map<String, dynamic> ruleData) async {
    return await put('/api/admin/rules/$ruleId', body: ruleData);
  }
  
  // Delete rule
  Future<Map<String, dynamic>> deleteRule(String ruleId) async {
    return await delete('/api/admin/rules/$ruleId');
  }
  
  // Toggle rule active status
  Future<Map<String, dynamic>> toggleRuleActive(String ruleId, bool isActive) async {
    final response = await http.patch(
      Uri.parse('$baseUrl/api/admin/rules/$ruleId/toggle?is_active=$isActive'),
      headers: _getHeaders(),
    ).timeout(ApiConfig.receiveTimeout);
    
    return _handleResponse(response);
  }
  
  // Test rule with sample text
  Future<Map<String, dynamic>> testRule(String ruleId, String text, Map<String, dynamic>? context) async {
    return await post('/api/admin/rules/$ruleId/test', body: {
      'text': text,
      'context': context ?? {},
    });
  }
  
  // Get rule parameters
  Future<Map<String, dynamic>> getRuleParameters({int skip = 0, int limit = 100}) async {
    return await get('/api/admin/rules/parameters/?skip=$skip&limit=$limit');
  }
  
  // Get single parameter
  Future<Map<String, dynamic>> getRuleParameter(String paramName) async {
    return await get('/api/admin/rules/parameters/$paramName');
  }
  
  // Create parameter
  Future<Map<String, dynamic>> createRuleParameter(Map<String, dynamic> paramData) async {
    return await post('/api/admin/rules/parameters/', body: paramData);
  }
  
  // Update parameter
  Future<Map<String, dynamic>> updateRuleParameter(String paramName, Map<String, dynamic> paramData) async {
    return await put('/api/admin/rules/parameters/$paramName', body: paramData);
  }
  
  // Get rule statistics
  Future<Map<String, dynamic>> getRuleStatistics() async {
    return await get('/api/admin/rules/statistics/');
  }
  
  // Get rule audit logs
  Future<Map<String, dynamic>> getRuleAuditLogs({
    String? ruleId,
    String? action,
    int skip = 0,
    int limit = 100,
  }) async {
    final params = <String, String>{
      'skip': skip.toString(),
      'limit': limit.toString(),
    };
    
    if (ruleId != null) params['rule_id'] = ruleId;
    if (action != null) params['action'] = action;
    
    final queryString = params.entries
        .map((e) => '${e.key}=${Uri.encodeComponent(e.value)}')
        .join('&');
    
    return await get('/api/admin/rules/audit-logs/?$queryString');
  }
  
  // Get rule engine health
  Future<Map<String, dynamic>> getRuleEngineHealth() async {
    return await get('/api/admin/rules/health');
  }
  
  // Bulk activate/deactivate rules
  Future<Map<String, dynamic>> bulkActivateRules(List<String> ruleIds, bool isActive) async {
    return await post('/api/admin/rules/bulk/activate', body: {
      'rule_ids': ruleIds,
      'is_active': isActive,
    });
  }
  
  // Bulk delete rules
  Future<Map<String, dynamic>> bulkDeleteRules(List<String> ruleIds) async {
    return await post('/api/admin/rules/bulk/delete', body: {
      'rule_ids': ruleIds,
    });
  }
}

// Singleton instance
final apiService = ApiService();
