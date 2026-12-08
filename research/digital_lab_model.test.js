'use strict';

const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const model = require('./digital_lab_model.js');

test('adjacent and rook moves respect blockers and board edges', () => {
  const board = Array(64).fill(0);
  board[8] = 1;
  board[10] = -1;
  const original = board.slice();
  const adjacent = model.legalMoves(board, 1, 'adjacent');
  const rook = model.legalMoves(board, 1, 'rook');
  assert.deepEqual(board, original);
  assert.ok(adjacent.some(([from, to]) => from === 8 && to === 9));
  assert.ok(rook.some(([from, to]) => from === 8 && to === 9));
  assert.equal(adjacent.some(([from, to]) => from === 8 && to === 24), false);
  assert.ok(rook.some(([from, to]) => from === 8 && to === 24));
  assert.equal(rook.some(([from, to]) => from === 8 && to === 11), false);
  assert.ok(rook.some(([from, to]) => from === 8 && to === 16));

  board.fill(0);
  board[7] = 1;
  assert.equal(model.legalMoves(board, 1, 'rook').some(([, to]) => to === 8), false);
  board.fill(0);
  board[9] = 1;
  const moves = model.legalMoves(board, 1, 'rook');
  assert.equal(moves.some(([, to]) => to === 16), false);
  assert.equal(moves.some(([, to]) => to === 17), true);
});

test('one move captures multiple opponents without changing remaining counts incorrectly', () => {
  const board = Array(64).fill(0);
  board[27] = 1;
  board[29] = -1;
  board[30] = 1;
  board[20] = -1;
  board[12] = 1;

  const captured = model.applyMove(board, 1, 27, 28, 'adjacent');
  assert.deepEqual(captured.sort((a, b) => a - b), [20, 29]);
  assert.equal(board[28], 1);
  assert.equal(board[20], 0);
  assert.equal(board[29], 0);
  assert.deepEqual(model.countPieces(board), { white: 3, black: 0 });
});

test('a sandwich capture removes exactly one opponent', () => {
  const board = Array(64).fill(0);
  board[9] = 1;
  board[11] = -1;
  board[12] = 1;
  assert.deepEqual(model.applyMove(board, 1, 9, 10, 'adjacent'), [11]);
  assert.deepEqual(model.countPieces(board), { white: 2, black: 0 });
});

test('initial positions are seed-reproducible, balanced, and leave the center empty', () => {
  for (const seed of [0, 17, 999999]) {
    const board = model.initialPosition(seed);
    assert.deepEqual(board, model.initialPosition(seed));
    assert.deepEqual(model.countPieces(board), { white: 30, black: 30 });
    for (const index of [27, 28, 35, 36]) assert.equal(board[index], 0);
  }
});

test('terminal reason reports blocked play without declaring a winner', () => {
  const board = Array(64).fill(-1);
  board[0] = 1;
  board[63] = -1;
  assert.equal(model.terminalReason(board, 1, 'adjacent'), 'no_legal_move');
  assert.equal(model.terminalReason(board, 1, 'rook'), 'no_legal_move');
  board[0] = 0;
  assert.equal(model.terminalReason(board, 1, 'adjacent'), 'no_pieces');
});

test('random move helper only returns a currently legal move', () => {
  const board = Array(64).fill(0);
  board[9] = 1;
  const move = model.randomLegalMove(board, 1, 'adjacent', () => 0);
  assert.deepEqual(move, [9, 17]);
  assert.equal(model.randomLegalMove(board, -1, 'adjacent'), null);
});

test('exhibition victory rules cover elimination, blockade, mutual blockade, and draw limit', () => {
  const capturedBoard = Array(64).fill(0);
  capturedBoard[26] = 1;
  capturedBoard[28] = -1;
  capturedBoard[29] = 1;
  model.applyMove(capturedBoard, 1, 26, 27, 'adjacent');
  assert.deepEqual(model.gameOutcome(capturedBoard, -1, 'adjacent', 1), {
    reason: 'no_pieces',
    winner: 1,
  });

  const oneSideBlocked = Array(64).fill(-1);
  oneSideBlocked[0] = 1;
  oneSideBlocked[63] = 0;
  assert.deepEqual(model.gameOutcome(oneSideBlocked, 1, 'adjacent', 1), {
    reason: 'no_legal_move',
    winner: -1,
  });

  const bothBlocked = Array(64).fill(-1);
  bothBlocked[0] = 1;
  assert.deepEqual(model.gameOutcome(bothBlocked, 1, 'adjacent', 1), {
    reason: 'both_blocked',
    winner: 0,
  });

  const openBoard = Array(64).fill(0);
  openBoard[0] = 1;
  openBoard[63] = -1;
  assert.deepEqual(model.gameOutcome(openBoard, 1, 'adjacent', 200), {
    reason: 'turn_limit',
    winner: 0,
  });
});

test('playable-game outcomes do not modify the published Python CSV', () => {
  const csvPath = path.join(__dirname, 'simulation_v2_500x2.csv');
  const digest = () => crypto.createHash('sha256').update(fs.readFileSync(csvPath)).digest('hex');
  const before = digest();
  const board = model.initialPosition(22);
  const move = model.randomLegalMove(board, 1, 'adjacent', () => 0);
  if (move) model.applyMove(board, 1, move[0], move[1], 'adjacent');
  model.gameOutcome(board, -1, 'adjacent', 1);
  assert.equal(digest(), before);
});
