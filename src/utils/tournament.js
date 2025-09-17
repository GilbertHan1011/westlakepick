export function shuffleArray(array) {
  const shuffled = [...array];
  for (let i = shuffled.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]];
  }
  return shuffled;
}

export function createTournamentBracket(participants) {
  if (participants.length === 0) return [];
  if (participants.length === 1) return [[[participants[0]]]];

  const shuffled = shuffleArray(participants);
  console.log('Shuffled participants:', shuffled.map(p => p.name));

  const rounds = [];
  let currentRound = [...shuffled];

  // Create first round pairs
  const firstRoundPairs = [];
  for (let i = 0; i < currentRound.length; i += 2) {
    if (i + 1 < currentRound.length) {
      firstRoundPairs.push([currentRound[i], currentRound[i + 1]]);
    } else {
      // Bye - single participant advances
      firstRoundPairs.push([currentRound[i]]);
    }
  }
  rounds.push(firstRoundPairs);
  console.log('First round pairs:', firstRoundPairs);

  // Create empty subsequent rounds
  let nextRoundSize = Math.ceil(firstRoundPairs.length / 2);
  while (nextRoundSize > 0) {
    const nextRoundPairs = [];
    for (let i = 0; i < nextRoundSize; i++) {
      nextRoundPairs.push([]);
    }
    rounds.push(nextRoundPairs);
    if (nextRoundSize === 1) break;
    nextRoundSize = Math.ceil(nextRoundSize / 2);
  }

  console.log('Created tournament bracket with rounds:', rounds);
  return rounds;
}

export function advanceWinner(rounds, roundIndex, pairIndex, winnerId) {
  const updatedRounds = rounds.map(round => round.map(pair => [...pair]));

  console.log('advanceWinner: roundIndex:', roundIndex, 'pairIndex:', pairIndex, 'winnerId:', winnerId);

  // Mark current pair as completed by replacing it with the winner only
  const currentPair = updatedRounds[roundIndex][pairIndex];
  const winner = currentPair.find(p => p.id === winnerId);
  console.log('Winner advancing:', winner);

  if (!winner) {
    console.log('Error: Winner not found in current pair');
    return updatedRounds;
  }

  // Mark this pair as completed by making it a single-element array (winner only)
  updatedRounds[roundIndex][pairIndex] = [winner];

  // If this is not the final round, advance winner to next round
  if (roundIndex < updatedRounds.length - 1) {
    const nextRoundIndex = roundIndex + 1;
    const nextPairIndex = Math.floor(pairIndex / 2);

    console.log('Advancing to next round:', nextRoundIndex, 'pair:', nextPairIndex);

    // Ensure next round exists
    if (!updatedRounds[nextRoundIndex]) {
      updatedRounds[nextRoundIndex] = [];
    }
    if (!updatedRounds[nextRoundIndex][nextPairIndex]) {
      updatedRounds[nextRoundIndex][nextPairIndex] = [];
    }

    // Add winner to appropriate position in next round
    if (pairIndex % 2 === 0) {
      // Even pair index - goes to position 0
      updatedRounds[nextRoundIndex][nextPairIndex][0] = winner;
    } else {
      // Odd pair index - goes to position 1
      updatedRounds[nextRoundIndex][nextPairIndex][1] = winner;
    }

    console.log('Winner placed in next round at position:', pairIndex % 2);
  }

  console.log('Updated rounds after advancing winner:', updatedRounds);
  return updatedRounds;
}

export function getNextBattle(rounds) {
  console.log('getNextBattle: Looking for next battle in rounds:', rounds);

  for (let roundIndex = 0; roundIndex < rounds.length; roundIndex++) {
    const round = rounds[roundIndex];
    console.log(`Checking round ${roundIndex}:`, round);

    for (let pairIndex = 0; pairIndex < round.length; pairIndex++) {
      const pair = round[pairIndex];
      console.log(`  Pair ${pairIndex}:`, pair, 'length:', pair.length);

      // A battle is ready when we have exactly 2 participants
      if (pair.length === 2) {
        console.log(`Found next battle: Round ${roundIndex}, Pair ${pairIndex}`);
        return { roundIndex, pairIndex, pair };
      }
    }
  }

  console.log('No more battles found - tournament complete or error');
  return null;
}

export function getTournamentWinner(rounds) {
  if (rounds.length === 0) return null;

  const lastRound = rounds[rounds.length - 1];
  if (lastRound.length === 1 && lastRound[0].length === 1) {
    return lastRound[0][0];
  }

  return null;
}

export function isTournamentComplete(rounds) {
  return getTournamentWinner(rounds) !== null;
}