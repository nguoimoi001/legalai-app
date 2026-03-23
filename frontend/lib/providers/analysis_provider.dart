import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'dart:typed_data';
import 'dart:async';
import 'dart:convert';
import 'package:shared_preferences/shared_preferences.dart';
import '../services/api_service.dart';
import 'progress_provider.dart'; // Import to read progress from progressProvider

/// Trạng thái của quá trình phân tích
enum AnalysisStatus {
  idle,       // Chưa có gì
  uploading,  // Đang upload file
  analyzing,  // Đang phân tích AI
  completed,  // Hoàn thành
  error,      // Lỗi
}

/// State cho phân tích hợp đồng
class AnalysisState {
  final AnalysisStatus status;
  final String? fileName;
  final int? fileSize;
  final double progress;
  final String? contractId;
  final Map<String, dynamic>? result;
  final String? errorMessage;
  final DateTime? startTime;
  final bool isMinimized;
  final bool isPolling; // Đang polling từ backend

  AnalysisState({
    this.status = AnalysisStatus.idle,
    this.fileName,
    this.fileSize,
    this.progress = 0.0,
    this.contractId,
    this.result,
    this.errorMessage,
    this.startTime,
    this.isMinimized = false,
    this.isPolling = false,
  });

  bool get isActive => status == AnalysisStatus.uploading || status == AnalysisStatus.analyzing;
  bool get hasResult => status == AnalysisStatus.completed && result != null;
  
  Duration? get elapsedTime {
    if (startTime == null) return null;
    return DateTime.now().difference(startTime!);
  }

  AnalysisState copyWith({
    AnalysisStatus? status,
    String? fileName,
    int? fileSize,
    double? progress,
    String? contractId,
    Map<String, dynamic>? result,
    String? errorMessage,
    DateTime? startTime,
    bool? isMinimized,
    bool? isPolling,
  }) {
    return AnalysisState(
      status: status ?? this.status,
      fileName: fileName ?? this.fileName,
      fileSize: fileSize ?? this.fileSize,
      progress: progress ?? this.progress,
      contractId: contractId ?? this.contractId,
      result: result ?? this.result,
      errorMessage: errorMessage ?? this.errorMessage,
      startTime: startTime ?? this.startTime,
      isMinimized: isMinimized ?? this.isMinimized,
      isPolling: isPolling ?? this.isPolling,
    );
  }

  AnalysisState reset() {
    return AnalysisState();
  }
}

/// Provider quản lý phân tích hợp đồng - global state đồng bộ với progressProvider
class AnalysisNotifier extends StateNotifier<AnalysisState> {
  Timer? _progressTimer;
  static const String _storageKey = 'analysis_state';
  final Ref _ref; // Add ref to access other providers
  
  AnalysisNotifier(this._ref) : super(AnalysisState()) {
    // Load state và check backend khi khởi tạo
    _initializeState();
    
    // Listen to progressProvider changes for real-time sync
    _listenToProgressProvider();
  }

  @override
  void dispose() {
    _progressTimer?.cancel();
    super.dispose();
  }
  
  /// Listen to progressProvider for real-time progress updates
  void _listenToProgressProvider() {
    // Watch progressProvider and sync progress immediately
    _ref.listen<ProgressState>(
      progressProvider,
      (previous, next) {
        // Only update if we're currently analyzing
        if (state.status == AnalysisStatus.analyzing && state.contractId != null) {
          final contractProgress = next.contracts[state.contractId];
          
          if (contractProgress != null) {
            // Sync progress immediately when progressProvider updates
            state = state.copyWith(
              progress: contractProgress.progress / 100.0,
            );
            
            print('[AnalysisProvider] Synced from progressProvider: ${contractProgress.progress}%');
            
            // Check if completed
            if (contractProgress.isComplete) {
              _handleCompletion();
            } else if (contractProgress.hasError) {
              _handleError(contractProgress.errorMessage ?? 'Phân tích thất bại');
            }
          }
        }
      },
    );
  }
  
  /// Handle completion
  Future<void> _handleCompletion() async {
    if (state.contractId == null) return;
    
    try {
      final statusResponse = await apiService.getContractStatus(state.contractId!);
      
      state = state.copyWith(
        status: AnalysisStatus.completed,
        progress: 1.0,
        result: statusResponse,
        isPolling: false,
      );
      await _saveToStorage();
    } catch (e) {
      print('[AnalysisProvider] Error getting completion status: $e');
    }
  }
  
  /// Handle error
  Future<void> _handleError(String errorMessage) async {
    state = state.copyWith(
      status: AnalysisStatus.error,
      errorMessage: errorMessage,
      isPolling: false,
    );
    await _clearStorage();
  }

  /// Khởi tạo state - kiểm tra cả local storage và backend
  Future<void> _initializeState() async {
    try {
      // Đầu tiên load từ local storage
      await _loadFromStorage();
      
      // Sau đó check backend xem có job đang chạy không
      // Delay một chút để đảm bảo auth token đã được set
      await Future.delayed(const Duration(milliseconds: 500));
      await _checkBackendForProcessingJobs();
    } catch (e) {
      print('Error initializing analysis state: $e');
    }
  }

  /// Kiểm tra backend xem có contract đang processing không
  Future<void> _checkBackendForProcessingJobs() async {
    try {
      final response = await apiService.getProcessingContracts();
      final processingContracts = response['processing_contracts'] as List? ?? [];
      
      if (processingContracts.isNotEmpty) {
        // Có contract đang processing - bắt đầu polling
        final contract = processingContracts.first;
        final contractId = contract['contract_id'] as String;
        final fileName = contract['file_name'] as String;
        final startedAt = contract['started_at'] != null 
            ? DateTime.parse(contract['started_at']) 
            : DateTime.now();
        
        print('[AnalysisProvider] Found processing contract: $contractId');
        
        // Get current progress from backend
        try {
          final progressResponse = await apiService.getContractProgress(contractId);
          final progress = (progressResponse['progress'] as num?)?.toDouble() ?? 0.0;
          
          state = AnalysisState(
            status: AnalysisStatus.analyzing,
            fileName: fileName,
            contractId: contractId,
            startTime: startedAt,
            progress: progress / 100.0, // Convert 0-100 to 0.0-1.0
            isMinimized: false,
            isPolling: true,
          );
        } catch (e) {
          // Fallback if progress endpoint fails
          state = AnalysisState(
            status: AnalysisStatus.analyzing,
            fileName: fileName,
            contractId: contractId,
            startTime: startedAt,
            progress: 0.15,
            isMinimized: false,
            isPolling: true,
          );
        }
        
        // Progress will be synced automatically via _listenToProgressProvider
      }
    } catch (e) {
      print('Error checking backend for processing jobs: $e');
      // Không throw error - có thể chưa đăng nhập
    }
  }

  /// Load state từ SharedPreferences
  Future<void> _loadFromStorage() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final jsonStr = prefs.getString(_storageKey);
      if (jsonStr != null) {
        final data = jsonDecode(jsonStr);
        
        final status = AnalysisStatus.values.firstWhere(
          (e) => e.name == data['status'],
          orElse: () => AnalysisStatus.idle,
        );
        
        // Chỉ restore nếu completed
        if (status == AnalysisStatus.completed) {
          state = AnalysisState(
            status: status,
            fileName: data['fileName'],
            fileSize: data['fileSize'],
            progress: (data['progress'] as num?)?.toDouble() ?? 1.0,
            contractId: data['contractId'],
            result: data['result'] != null ? Map<String, dynamic>.from(data['result']) : null,
            isMinimized: data['isMinimized'] ?? false,
          );
        }
        // Nếu đang analyzing - sẽ được handle bởi _checkBackendForProcessingJobs
      }
    } catch (e) {
      print('Error loading analysis state: $e');
    }
  }

  /// Save state vào SharedPreferences
  Future<void> _saveToStorage() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final data = {
        'status': state.status.name,
        'fileName': state.fileName,
        'fileSize': state.fileSize,
        'progress': state.progress,
        'contractId': state.contractId,
        'result': state.result,
        'isMinimized': state.isMinimized,
      };
      await prefs.setString(_storageKey, jsonEncode(data));
    } catch (e) {
      print('Error saving analysis state: $e');
    }
  }

  /// Clear storage
  Future<void> _clearStorage() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.remove(_storageKey);
    } catch (e) {
      print('Error clearing analysis state: $e');
    }
  }

  /// Bắt đầu phân tích hợp đồng mới - KHÔNG BLOCKING UI
  Future<String?> startAnalysis(Uint8List fileBytes, String fileName) async {
    // Cancel any existing timers
    _progressTimer?.cancel();
    
    state = AnalysisState(
      status: AnalysisStatus.uploading,
      fileName: fileName,
      fileSize: fileBytes.length,
      progress: 0.05, // Start at 5%
      startTime: DateTime.now(),
      isMinimized: false,
    );
    
    // Save to storage
    _saveToStorage();

    // Cập nhật trạng thái analyzing
    state = state.copyWith(
      progress: 0.10, // 10% after upload starts
      status: AnalysisStatus.analyzing,
    );
    _saveToStorage();

    // Gọi API KHÔNG await - để UI responsive
    return await _performAnalysis(fileBytes, fileName);
  }
  
  /// Thực hiện phân tích trong background
  Future<String?> _performAnalysis(Uint8List fileBytes, String fileName) async {
    try {
      // Gọi API upload - backend trả về ngay với status "processing"
      final result = await apiService.uploadContract(fileBytes, fileName);
      
      final contractId = result['contract_id'] as String;
      final status = result['status'] as String;
      
      print('[AnalysisProvider] Upload response: contractId=$contractId, status=$status');
      
      // Lưu contractId
      state = state.copyWith(
        contractId: contractId,
        progress: 0.15, // 15% after upload completes
      );
      await _saveToStorage();
      
      if (status == 'processing') {
        // Backend đang xử lý trong background
        // Progress will be synced automatically via _listenToProgressProvider
        print('[AnalysisProvider] Processing started, will sync from progressProvider');
      } else if (status == 'completed') {
        // Hoàn thành ngay (file nhỏ hoặc cache)
        _progressTimer?.cancel();
        state = state.copyWith(
          status: AnalysisStatus.completed,
          progress: 1.0,
          result: result,
          isPolling: false,
        );
        await _saveToStorage();
      }
      
      return contractId;
    } catch (e) {
      _progressTimer?.cancel();
      state = state.copyWith(
        status: AnalysisStatus.error,
        errorMessage: e.toString(),
        isPolling: false,
      );
      await _clearStorage();
      return null;
    }
  }

  /// Thu nhỏ widget phân tích
  void minimize() {
    state = state.copyWith(isMinimized: true);
    _saveToStorage();
  }

  /// Mở rộng widget phân tích
  void maximize() {
    state = state.copyWith(isMinimized: false);
    _saveToStorage();
  }

  /// Toggle trạng thái thu nhỏ
  void toggleMinimize() {
    state = state.copyWith(isMinimized: !state.isMinimized);
    _saveToStorage();
  }

  /// Reset về trạng thái ban đầu
  void reset() {
    _progressTimer?.cancel();
    state = state.reset();
    _clearStorage();
  }

  /// Đóng thông báo hoàn thành
  void dismiss() {
    if (state.status == AnalysisStatus.completed || state.status == AnalysisStatus.error) {
      _progressTimer?.cancel();
      state = state.reset();
      _clearStorage();
    }
  }
  
  /// Refresh state từ backend (gọi khi cần)
  Future<void> refreshFromBackend() async {
    await _checkBackendForProcessingJobs();
  }
}

/// Provider global cho analysis state
final analysisProvider = StateNotifierProvider<AnalysisNotifier, AnalysisState>(
  (ref) => AnalysisNotifier(ref),
);
