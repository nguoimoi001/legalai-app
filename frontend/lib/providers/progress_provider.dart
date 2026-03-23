import 'dart:async';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../services/api_service.dart';

// Progress state for a single contract
class ContractProgress {
  final String contractId;
  final String fileName;
  final String status;
  final int progress; // 0-100
  final int currentClause;
  final int totalClauses;
  final String message;
  final bool isComplete;
  final bool hasError;
  final String? errorMessage;

  ContractProgress({
    required this.contractId,
    required this.fileName,
    required this.status,
    required this.progress,
    required this.currentClause,
    required this.totalClauses,
    required this.message,
    required this.isComplete,
    required this.hasError,
    this.errorMessage,
  });

  factory ContractProgress.fromJson(Map<String, dynamic> json) {
    return ContractProgress(
      contractId: json['contract_id'] ?? '',
      fileName: json['file_name'] ?? '',
      status: json['status'] ?? 'pending',
      progress: json['progress'] ?? 0,
      currentClause: json['current_clause'] ?? 0,
      totalClauses: json['total_clauses'] ?? 0,
      message: json['message'] ?? 'Đang xử lý...',
      isComplete: json['is_complete'] ?? false,
      hasError: json['has_error'] ?? false,
      errorMessage: json['error_message'],
    );
  }

  ContractProgress copyWith({
    String? contractId,
    String? fileName,
    String? status,
    int? progress,
    int? currentClause,
    int? totalClauses,
    String? message,
    bool? isComplete,
    bool? hasError,
    String? errorMessage,
  }) {
    return ContractProgress(
      contractId: contractId ?? this.contractId,
      fileName: fileName ?? this.fileName,
      status: status ?? this.status,
      progress: progress ?? this.progress,
      currentClause: currentClause ?? this.currentClause,
      totalClauses: totalClauses ?? this.totalClauses,
      message: message ?? this.message,
      isComplete: isComplete ?? this.isComplete,
      hasError: hasError ?? this.hasError,
      errorMessage: errorMessage ?? this.errorMessage,
    );
  }
}

// Progress state for all contracts
class ProgressState {
  final Map<String, ContractProgress> contracts;
  final bool isPolling;
  final bool isMinimized;

  ProgressState({
    required this.contracts,
    required this.isPolling,
    this.isMinimized = false,
  });

  ProgressState copyWith({
    Map<String, ContractProgress>? contracts,
    bool? isPolling,
    bool? isMinimized,
  }) {
    return ProgressState(
      contracts: contracts ?? this.contracts,
      isPolling: isPolling ?? this.isPolling,
      isMinimized: isMinimized ?? this.isMinimized,
    );
  }

  // Get active (processing) contracts
  List<ContractProgress> get activeContracts {
    return contracts.values
        .where((c) => !c.isComplete && !c.hasError)
        .toList();
  }

  // Check if any contract is processing
  bool get hasActiveJobs => activeContracts.isNotEmpty;
}

// Progress Provider
class ProgressNotifier extends StateNotifier<ProgressState> {
  final ApiService _apiService;
  Timer? _pollingTimer;

  ProgressNotifier(this._apiService)
      : super(ProgressState(contracts: {}, isPolling: false)) {
    // KHÔNG restore từ storage - nếu tắt web thì coi như cancelled
    _markAbandonedJobsAsCancelled();
  }
  
  // Mark các jobs đang chạy trong DB là cancelled khi app restart
  Future<void> _markAbandonedJobsAsCancelled() async {
    try {
      await _apiService.post('/api/contracts/cancel-abandoned');
      print('[ProgressProvider] Marked abandoned jobs as cancelled');
    } catch (e) {
      print('[ProgressProvider] Error marking abandoned jobs: $e');
    }
  }

  // Toggle minimize
  void toggleMinimize() {
    state = state.copyWith(isMinimized: !state.isMinimized);
  }

  void minimize() {
    state = state.copyWith(isMinimized: true);
  }

  void maximize() {
    state = state.copyWith(isMinimized: false);
  }

  // Start tracking a new contract
  void startTracking(String contractId, String fileName) {
    final progress = ContractProgress(
      contractId: contractId,
      fileName: fileName,
      status: 'processing',
      progress: 0,
      currentClause: 0,
      totalClauses: 0,
      message: 'Đang bắt đầu phân tích...',
      isComplete: false,
      hasError: false,
    );

    final newContracts = Map<String, ContractProgress>.from(state.contracts);
    newContracts[contractId] = progress;

    state = state.copyWith(contracts: newContracts, isMinimized: false);
    _startPolling();
  }

  // Stop tracking a contract
  void stopTracking(String contractId) {
    final newContracts = Map<String, ContractProgress>.from(state.contracts);
    newContracts.remove(contractId);

    state = state.copyWith(contracts: newContracts);

    if (!state.hasActiveJobs) {
      _stopPolling();
    }
  }

  // Update progress for a contract
  void updateProgress(String contractId, ContractProgress progress) {
    final newContracts = Map<String, ContractProgress>.from(state.contracts);
    newContracts[contractId] = progress;

    state = state.copyWith(contracts: newContracts);

    // Auto-remove completed or failed contracts after 10 seconds
    if (progress.isComplete || progress.hasError) {
      Future.delayed(const Duration(seconds: 10), () {
        stopTracking(contractId);
      });
    }
  }

  // Poll all active contracts
  Future<void> pollProgress() async {
    if (!state.hasActiveJobs) {
      _stopPolling();
      return;
    }

    for (final contractId in state.contracts.keys) {
      final current = state.contracts[contractId]!;
      if (current.isComplete || current.hasError) continue;

      try {
        final response = await _apiService.getContractProgress(contractId);
        final progress = ContractProgress.fromJson(response);
        updateProgress(contractId, progress);
      } catch (e) {
        print('[ProgressProvider] Error polling $contractId: $e');
      }
    }
  }

  // Start polling timer
  void _startPolling() {
    if (_pollingTimer != null && _pollingTimer!.isActive) return;

    state = state.copyWith(isPolling: true);
    _pollingTimer = Timer.periodic(const Duration(seconds: 2), (_) {
      pollProgress();
    });
    print('[ProgressProvider] Started polling');
  }

  // Stop polling timer
  void _stopPolling() {
    _pollingTimer?.cancel();
    _pollingTimer = null;
    state = state.copyWith(isPolling: false);
    print('[ProgressProvider] Stopped polling');
  }

  // Clear all completed/failed contracts
  void clearCompleted() {
    final newContracts = Map<String, ContractProgress>.from(state.contracts);
    newContracts.removeWhere((_, c) => c.isComplete || c.hasError);

    state = state.copyWith(contracts: newContracts);

    if (!state.hasActiveJobs) {
      _stopPolling();
    }
  }

  @override
  void dispose() {
    _stopPolling();
    super.dispose();
  }
}

// Provider instance
final progressProvider =
    StateNotifierProvider<ProgressNotifier, ProgressState>((ref) {
  final apiService = ref.watch(apiServiceProvider);
  return ProgressNotifier(apiService);
});

// Helper provider to get specific contract progress
final contractProgressProvider =
    Provider.family<ContractProgress?, String>((ref, contractId) {
  final state = ref.watch(progressProvider);
  return state.contracts[contractId];
});

