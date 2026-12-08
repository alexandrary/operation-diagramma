(function (root) {
  'use strict';

  const SIZE = 8;
  const CENTER = new Set([27, 28, 35, 36]);
  const DIRECTIONS = [[1, 0], [-1, 0], [0, 1], [0, -1]];

  function validatePlayer(player) {
    if (player !== 1 && player !== -1) {
      throw new RangeError('Player must be 1 or -1.');
    }
  }

  function validateMode(mode) {
    if (mode !== 'adjacent' && mode !== 'rook') {
      throw new RangeError('Mode must be adjacent or rook.');
    }
  }

  function validateBoard(board) {
    if (!Array.isArray(board) || board.length !== SIZE * SIZE) {
      throw new TypeError('Board must contain exactly 64 cells.');
    }
  }

  function step(index, dr, dc) {
    if (!Number.isInteger(index) || index < 0 || index >= SIZE * SIZE) {
      return null;
    }
    const row = Math.floor(index / SIZE) + dr;
    const column = index % SIZE + dc;
    return row < 0 || row >= SIZE || column < 0 || column >= SIZE
      ? null
      : row * SIZE + column;
  }

  function legalMoves(board, player, mode) {
    validateBoard(board);
    validatePlayer(player);
    validateMode(mode);
    const moves = [];
    for (let from = 0; from < board.length; from += 1) {
      if (board[from] !== player) continue;
      for (const [dr, dc] of DIRECTIONS) {
        let to = step(from, dr, dc);
        while (to !== null && board[to] === 0) {
          moves.push([from, to]);
          if (mode === 'adjacent') break;
          to = step(to, dr, dc);
        }
      }
    }
    return moves;
  }

  function applyMove(board, player, from, to, mode) {
    validateBoard(board);
    validatePlayer(player);
    validateMode(mode);
    if (!legalMoves(board, player, mode).some(([start, end]) => start === from && end === to)) {
      throw new RangeError('Move is not legal in the selected mode.');
    }

    board[from] = 0;
    board[to] = player;
    const captured = [];
    for (const [dr, dc] of DIRECTIONS) {
      const enemy = step(to, dr, dc);
      const ally = enemy === null ? null : step(enemy, dr, dc);
      if (enemy !== null && ally !== null && board[enemy] === -player && board[ally] === player) {
        captured.push(enemy);
      }
    }
    for (const index of captured) board[index] = 0;
    return captured;
  }

  function countPieces(board) {
    validateBoard(board);
    return {
      white: board.filter((piece) => piece === 1).length,
      black: board.filter((piece) => piece === -1).length,
    };
  }

  function terminalReason(board, player, mode) {
    const counts = countPieces(board);
    if (counts.white === 0 || counts.black === 0) return 'no_pieces';
    return legalMoves(board, player, mode).length === 0 ? 'no_legal_move' : null;
  }

  function gameOutcome(board, sideToMove, mode, turns, turnLimit = 200) {
    validateBoard(board);
    validatePlayer(sideToMove);
    validateMode(mode);
    if (!Number.isSafeInteger(turns) || turns < 0) {
      throw new RangeError('Turn count must be a non-negative integer.');
    }
    if (!Number.isSafeInteger(turnLimit) || turnLimit < 1) {
      throw new RangeError('Turn limit must be a positive integer.');
    }

    const counts = countPieces(board);
    if (counts.white === 0 && counts.black === 0) return { reason: 'no_pieces', winner: 0 };
    if (counts.white === 0) return { reason: 'no_pieces', winner: -1 };
    if (counts.black === 0) return { reason: 'no_pieces', winner: 1 };

    const currentHasMoves = legalMoves(board, sideToMove, mode).length > 0;
    if (!currentHasMoves) {
      const opponentHasMoves = legalMoves(board, -sideToMove, mode).length > 0;
      return opponentHasMoves
        ? { reason: 'no_legal_move', winner: -sideToMove }
        : { reason: 'both_blocked', winner: 0 };
    }
    if (turns >= turnLimit) return { reason: 'turn_limit', winner: 0 };
    return null;
  }

  function seededRandom(seed) {
    let state = seed >>> 0;
    return function () {
      let value = state += 0x6d2b79f5;
      value = Math.imul(value ^ (value >>> 15), value | 1);
      value ^= value + Math.imul(value ^ (value >>> 7), value | 61);
      return ((value ^ (value >>> 14)) >>> 0) / 4294967296;
    };
  }

  function initialPosition(seed) {
    if (!Number.isSafeInteger(seed) || seed < 0 || seed > 999999) {
      throw new RangeError('Seed must be an integer from 0 to 999999.');
    }
    const random = seededRandom(seed);
    const board = Array(SIZE * SIZE).fill(0);
    const spaces = Array.from({ length: SIZE * SIZE }, (_, index) => index)
      .filter((index) => !CENTER.has(index));
    for (let index = spaces.length - 1; index > 0; index -= 1) {
      const other = Math.floor(random() * (index + 1));
      [spaces[index], spaces[other]] = [spaces[other], spaces[index]];
    }
    spaces.forEach((index, order) => {
      board[index] = order % 2 === 0 ? 1 : -1;
    });
    return board;
  }

  function randomLegalMove(board, player, mode, random = Math.random) {
    const moves = legalMoves(board, player, mode);
    if (moves.length === 0) return null;
    return moves[Math.floor(random() * moves.length)];
  }

  const model = {
    applyMove,
    countPieces,
    gameOutcome,
    initialPosition,
    legalMoves,
    randomLegalMove,
    terminalReason,
  };
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = model;
  } else {
    root.DiagrammaModel = model;
  }
})(globalThis);
