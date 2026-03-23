class ApiConfig {
  // Base URL - change this if backend is on different host/port
  static const String baseUrl = 'http://127.0.0.1:8000';
  
  // API endpoints
  static const String apiPrefix = '/api';
  
  // Auth endpoints
  static const String loginEndpoint = '$apiPrefix/auth/login';
  static const String meEndpoint = '$apiPrefix/auth/me';
  
  // User endpoints
  static const String usersEndpoint = '$apiPrefix/users';
  
  // Contract endpoints
  static const String contractsEndpoint = '$apiPrefix/contracts';
  
  // Dashboard endpoints
  static const String dashboardStatsEndpoint = '$apiPrefix/dashboard/stats';
  static const String recentContractsEndpoint = '$apiPrefix/dashboard/recent-contracts';
  
  // Legal rules endpoints
  static const String legalRulesEndpoint = '$apiPrefix/legal-rules';
  
  // Health check
  static const String healthEndpoint = '/health';
  
  // Timeout durations
  static const Duration connectTimeout = Duration(seconds: 30);
  static const Duration receiveTimeout = Duration(minutes: 10);  // Increased for AI analysis
  static const Duration uploadTimeout = Duration(minutes: 15);   // Extra time for file upload + AI
}
