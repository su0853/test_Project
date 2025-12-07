const express = require('express');
const router = express.Router();

// 載入 controller
const accidentsController = require('../controllers/accidentsController');

// GET /accidents/nearby
router.get('/nearby', accidentsController.getNearbyAccidents);

// 之後還可以在這裡加：
// router.get('/by-date', accidentsController.getByDate);

module.exports = router;
