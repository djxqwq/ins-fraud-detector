import request from './request'

// 用户相关
export const login = (data) => request.post('/user/login', data)
export const register = (data) => request.post('/user/register', data)
export const getUserInfo = () => request.get('/user/info')
export const getUserList = (params) => request.get('/user/list', { params })
export const updateUser = (data) => request.put('/user/update', data)
export const deleteUser = (id) => request.delete(`/user/delete/${id}`)

// 案件相关
export const createCase = (data) => request.post('/case/create', data)
export const getCaseList = (params) => request.get('/case/list', { params })
export const getCaseSources = () => request.get('/case/sources')
export const getCaseDetail = (id) => request.get(`/case/detail/${id}`)
export const deleteCase = (id) => request.delete(`/case/delete/${id}`)
export const importCases = (formData) => request.post('/case/import', formData, {
  headers: { 'Content-Type': 'multipart/form-data' }
})
export const exportCases = (params) => request.get('/case/export', {
  params,
  responseType: 'blob'
})
export const batchDeleteCases = (caseIds) => request.post('/case/batch-delete', { caseIds })
export const batchUpdateStatus = (caseIds, status, reviewResult) => request.post('/case/batch-status', {
  caseIds, status, reviewResult
})

// 风控预测相关
export const predictCase = (id) => request.post('/predict/single', { caseId: id })
export const batchPredict = () => request.post('/predict/batch', {}, { timeout: 120000 })
export const getFeatureImportance = () => request.get('/predict/feature-importance')
export const getModelInfo = () => request.get('/predict/model-info')

// AI相关（增加超时时间）
export const getAIReport = (id) => request.post('/ai/report', { caseId: id }, { timeout: 60000 })
export const getAIReviewSuggestion = (id) => request.post('/ai/review-suggestion', { caseId: id }, { timeout: 60000 })
export const getAIDataAnalysis = () => request.post('/ai/data-analysis', {}, { timeout: 60000 })
export const aiChat = (data) => request.post('/ai/chat', data, { timeout: 60000 })

// 审核相关
export const getReviewList = (params) => request.get('/review/pending', { params })
export const submitReview = (data) => request.post('/review/submit', data)
export const getReviewHistory = (params) => request.get('/review/history', { params })
export const addToReview = (caseId) => request.post('/review/add', { caseId })

// 数据统计
export const getDashboardData = () => request.get('/stats/dashboard')
export const getChartData = (params) => request.get('/stats/chart', { params })
export const getAlert = () => request.get('/stats/alert')

// 系统配置
export const getSystemConfig = () => request.get('/system/config')
export const updateSystemConfig = (data) => request.put('/system/config', data)
export const getModelList = () => request.get('/system/models')
export const uploadModel = (formData) => request.post('/system/model/upload', formData, {
  headers: { 'Content-Type': 'multipart/form-data' }
})
export const exportLogs = () => request.get('/system/logs/export', {
  responseType: 'blob'
})
export const switchModelVersion = (id) => request.put(`/system/model/switch/${id}`)
export const getLogs = (params) => request.get('/system/logs', { params })
