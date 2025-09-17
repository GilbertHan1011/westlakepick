import { useState, useEffect } from 'react';
import {
  createTournamentBracket,
  advanceWinner,
  getNextBattle,
  getTournamentWinner,
  isTournamentComplete
} from '../utils/tournament';

export function useTournament(participants) {
  const [rounds, setRounds] = useState([]);
  const [currentBattle, setCurrentBattle] = useState(null);
  const [winner, setWinner] = useState(null);
  const [isComplete, setIsComplete] = useState(false);
  const [battleHistory, setBattleHistory] = useState([]);
  const [rankings, setRankings] = useState({
    top2: [],
    top4: [],
    top8: []
  });

  useEffect(() => {
    if (participants && participants.length > 0) {
      console.log('Creating tournament with participants:', participants.length);
      const bracket = createTournamentBracket(participants);
      console.log('Created bracket:', bracket);
      setRounds(bracket);
      const firstBattle = getNextBattle(bracket);
      console.log('First battle:', firstBattle);
      setCurrentBattle(firstBattle);
      setWinner(null);
      setIsComplete(false);
      setBattleHistory([]);
    }
  }, [participants]);

  const selectWinner = (winnerId) => {
    console.log('selectWinner called with winnerId:', winnerId);
    console.log('currentBattle:', currentBattle);

    if (!currentBattle) {
      console.log('No current battle, returning early');
      return;
    }

    const { roundIndex, pairIndex, pair } = currentBattle;
    const winner = pair.find(p => p.id === winnerId);
    const loser = pair.find(p => p.id !== winnerId);

    console.log('Winner found:', winner);
    console.log('Loser found:', loser);

    setBattleHistory(prev => [...prev, {
      round: roundIndex + 1,
      pair: pairIndex + 1,
      winner,
      loser,
      timestamp: new Date()
    }]);

    const updatedRounds = advanceWinner(rounds, roundIndex, pairIndex, winnerId);
    console.log('Updated rounds after advancing winner:', updatedRounds);
    setRounds(updatedRounds);

    const nextBattle = getNextBattle(updatedRounds);
    console.log('Next battle:', nextBattle);
    setCurrentBattle(nextBattle);

    // Check for tournament completion and update rankings
    const tournamentWinner = getTournamentWinner(updatedRounds);
    console.log('Tournament winner check:', tournamentWinner);

    if (tournamentWinner) {
      console.log('Tournament complete! Winner:', tournamentWinner);

      // Calculate final rankings
      const finalRankings = calculateRankings(updatedRounds, battleHistory);
      console.log('Final rankings:', finalRankings);

      setRankings(finalRankings);
      setWinner(tournamentWinner);
      setIsComplete(true);
    } else {
      // Update live rankings during tournament
      const liveRankings = calculateLiveRankings(updatedRounds, battleHistory);
      setRankings(liveRankings);
      console.log('Tournament continuing...');
    }
  };

  const resetTournament = () => {
    if (participants && participants.length > 0) {
      const bracket = createTournamentBracket(participants);
      setRounds(bracket);
      setCurrentBattle(getNextBattle(bracket));
      setWinner(null);
      setIsComplete(false);
      setBattleHistory([]);
      setRankings({ top2: [], top4: [], top8: [] });
    }
  };

  const calculateRankings = (rounds, history) => {
    const rankings = { top2: [], top4: [], top8: [] };

    if (rounds.length === 0) return rankings;

    // Top 2: Final round participants
    const finalRound = rounds[rounds.length - 1];
    if (finalRound && finalRound[0]) {
      const finalPair = finalRound[0];
      if (finalPair.length >= 1) {
        rankings.top2 = [...finalPair];
        // Add runner-up from battle history
        const finalBattle = history.find(battle =>
          battle.round === rounds.length && battle.pair === 1
        );
        if (finalBattle && rankings.top2.length === 1) {
          rankings.top2.push(finalBattle.loser);
        }
      }
    }

    // Top 4: Semi-final participants
    if (rounds.length >= 2) {
      const semiFinalRound = rounds[rounds.length - 2];
      rankings.top4 = [];
      semiFinalRound.forEach(pair => {
        rankings.top4.push(...pair);
      });
    }

    // Top 8: Quarter-final participants
    if (rounds.length >= 3) {
      const quarterFinalRound = rounds[rounds.length - 3];
      rankings.top8 = [];
      quarterFinalRound.forEach(pair => {
        rankings.top8.push(...pair);
      });
    }

    return rankings;
  };

  const calculateLiveRankings = (rounds, history) => {
    // During tournament, show current advanced participants
    return calculateRankings(rounds, history);
  };

  const getRoundStats = () => {
    const totalRounds = rounds.length;
    const currentRound = currentBattle ? currentBattle.roundIndex + 1 : totalRounds;
    const remainingParticipants = rounds[currentBattle?.roundIndex || 0]?.reduce((count, pair) => {
      return count + (pair.length === 1 ? 1 : 2);
    }, 0) || 1;

    return {
      totalRounds,
      currentRound,
      remainingParticipants,
      totalBattles: battleHistory.length
    };
  };

  return {
    rounds,
    currentBattle,
    winner,
    isComplete,
    battleHistory,
    rankings,
    selectWinner,
    resetTournament,
    getRoundStats
  };
}